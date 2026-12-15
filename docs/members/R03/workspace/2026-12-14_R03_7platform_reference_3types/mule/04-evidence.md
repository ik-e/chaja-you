# 뮬 — 정의별 근거 연결 및 검증 상태

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

이 문서는 3종 레퍼런스의 지원 색인이다. 실제 원본 재판독이 아니라 STEP06~08에 기록된 관측 근거와 검토 상태를 보존한다. 원본과 보고·분석/색인, 화면 문맥과 속성/인과 증명을 구분한다. 고정 리비전과 원본 위치는 [공통 출처 색인](../SOURCE_INDEX.md)에 연결한다. 공백 ID의 상세 내용과 처리 분류는 아래 정의별로 제공한다.

<a id="page-mule-p01"></a>

### MULE-P01 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

대표 홈 / url_or_pattern / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L182); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L465); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P01; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P01; lines=2308, 2330; scope=개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [MS1][src-144] / [F][src-009]; 이전 참조: [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 홈 출발→개인레슨 연속 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1791 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / MULE-G01 |
| G08-1792 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G01 |
| G08-1793 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / MULE-G01 |
| G08-1794 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G01 |

<a id="page-mule-p02"></a>

> 후속 공개 웹 재관측: 비로그인 상태에서 글쓰기를 선택하니 같은 URL에서 아이디·비밀번호 로그인 창이 열렸다. 네이버·카카오 로그인 선택지도 표시됐다. [재조회 기록](#public-browser-recheck)

### MULE-P02 (page)

**판정:** 미확보 · 전체 접근·폼 완전성 미충족

로그인 화면 후보 / unknown / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 로그인·인증 만료 후 복귀 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L183); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L466); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P02; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P02; lines=2331, 2353; scope=로그인·인증 만료 후 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01M][src-145]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1795 | url_or_entry | R01 및 비교 자료에서 정확 주소/진입 위치 미확인; 다른 화면 또는 보고만 있을 수 있음 | N / MULE-G01 |
| G08-1796 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | N / MULE-G01 |
| G08-1797 | input_form_completeness | 이 페이지의 전체 입력 원본 또는 정확한 하위 화면 관측이 없어 필드 정의 불가. | R / MULE-G01 |
| G08-1798 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | N / MULE-G01 |

<a id="page-mule-p03"></a>

### MULE-P03 (page)

**판정:** 이전 직접 기록(재판독 제한) · 전체 접근·폼 완전성 미충족

개인레슨 게시판 / url_or_pattern / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 개인레슨 목록 → 글쓰기 진입 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1799 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / MULE-G01 |
| G08-1800 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G01 |
| G08-1801 | case_specific_limit | www 유무 주소 표기 차이; 동일 경로 리다이렉트/정규화 미검증. | R / MULE-G01 |
| G08-1802 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / MULE-G01 |
| G08-1803 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G01 |

<a id="page-mule-p04"></a>

### MULE-P04 (page)

**판정:** 직접 근거(일부 속성) · 전체 접근·폼 완전성 미충족

개인레슨 글 작성하기 / url_or_pattern / partial_field_definition

근거 정확성: 현재 원본에서 https://www.mule.co.kr/bbs/info/lesson?v=w; rows[1:12] 업무 관련 입력 요소; rows[0] 헤더 검색 제외. 수강료 min=0, step=1000, max=null; 본문 textarea; 탈잉 클래스 관리→만들기 메뉴(4종)→오프라인 생성 창→취소→목록 0건; 뮬 직접 글쓰기 URL 방문; 구분·제목 별표; 지역 무관, 주소검색 버튼, 홈페이지·전화·팩스·수강료·메인사진·사운드클라우드·본문; 메인사진 프리미엄/메인용 안내; 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함; 오후 생성/저장·다른 계정과 결합 금지; 원본 화면 녹화/HAR 아님; 하단 약관·저장·주소검색 팝업 자체 미확인

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | https://www.mule.co.kr/bbs/info/lesson?v=w; rows[1:12] 업무 관련 입력 요소; rows[0] 헤더 검색 제외. 수강료 min=0, step=1000, max=null; 본문 textarea | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-003](../SOURCE_INDEX.md#source-raw-003) | T11AM / M11 (별도 사례) | 탈잉 클래스 관리→만들기 메뉴(4종)→오프라인 생성 창→취소→목록 0건; 뮬 직접 글쓰기 URL 방문 | 오후 생성/저장·다른 계정과 결합 금지; 원본 화면 녹화/HAR 아님 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 구분·제목 별표; 지역 무관, 주소검색 버튼, 홈페이지·전화·팩스·수강료·메인사진·사운드클라우드·본문; 메인사진 프리미엄/메인용 안내 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-01

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1804 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / MULE-G02 |
| G08-1805 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G02 |
| G08-1806 | case_specific_limit | www 유무 및 끝 & 차이 보존. R03 직접 이동 읽기 전용과 R05 약관 동의 사례 분리. | R / MULE-G02 |
| G08-1807 | input_form_completeness | 실제 쓰기 요청 원문·서버 제약 미확보. 가격 0/1000 단위는 DOM 속성, 전화·외부 이미지 제약은 JS 보고. | R / MULE-G02 |
| G08-1808 | 원천 대응/접근 조건 | 직접 자료의 특정 사례 이외 조건과 주소/부모 전이는 입증되지 않음. | R / MULE-G02 |

<a id="page-mule-p04-1"></a>

### MULE-P04.1 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

주소검색 / entry_reference / partial_field_definition

근거 정확성: S14: 주소검색 열기/취소 Elements 보고. RAW-005는 부모 버튼만 보이며 주소 선택·저장 결과 아님. 이전 관측 범위: 주소검색 열기→취소→원래 안내 복귀 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1809 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / MULE-G02 |
| G08-1810 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G02 |
| G08-1811 | case_specific_limit | STEP05 주소검색 스크린샷 △→X(부모 글쓰기 화면). R05 주소검색 열기·취소 및 Elements 요약은 별개; 주소 선택/저장 미확인. | R / MULE-G02 |
| G08-1812 | input_form_completeness | 주소검색 팝업 원본 오연결 정정; 검색/취소 보고만, 결과 선택/반영·저장 미확인. | R / MULE-G02 |
| G08-1813 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G02 |

<a id="page-mule-p05"></a>

### MULE-P05 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

프리미엄 결제 / url_or_pattern / separate_scope_unresolved

근거 정확성: 이전 관측 범위: 작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1814 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / MULE-G03 |
| G08-1815 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G03 |
| G08-1816 | case_specific_limit | 프리미엄 진입 주소, 유료 결제 미실행. 무료 게시 결과와 구분. | R / MULE-G03 |
| G08-1817 | input_form_completeness | 프리미엄 1주 5,500원 표시 및 무료 분기 보고. 결제 입력 폼/전체 상품·요금 미관측; 결제 실행 금지. | R / MULE-G03 |
| G08-1818 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G03 |

<a id="page-mule-p06"></a>

### MULE-P06 (page)

**판정:** 이전 직접 기록(재판독 제한) · 전체 접근·폼 완전성 미충족

게시글 상세 / url_or_pattern / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 무료 선택 후 글 상세 표시 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1819 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / MULE-G01 |
| G08-1820 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G01 |
| G08-1821 | case_specific_limit | R04/R01 상세 주소와 기존 보고의 /m/lesson/{id} 동치 미확인. 동일 글 식별 검증 필요. | R / MULE-G01 |
| G08-1822 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / MULE-G01 |
| G08-1823 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G01 |

<a id="page-mule-p06-1"></a>

### MULE-P06.1 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

삭제 확인 / entry_reference / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 삭제 확인·포인트 차감 안내 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1824 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / MULE-G05 |
| G08-1825 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G05 |
| G08-1826 | input_form_completeness | 포인트 차감 안내의 실제 잔액/비용 및 취소 분기 미확인; 확인/취소는 동작으로 다룸. | R / MULE-G05 |
| G08-1827 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G05 |

<a id="page-mule-p06-2"></a>

### MULE-P06.2 (page)

**판정:** 이전 직접 기록(재판독 제한) · 전체 접근·폼 완전성 미충족

삭제 결과 안내 후보 / entry_reference / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 삭제 후 글 없음 안내 및 목록 복귀 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L190); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L473); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.2; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1828 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / MULE-G05 |
| G08-1829 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / MULE-G05 |
| G08-1830 | case_specific_limit | 목록 복귀 URL과 기존 상세 재조회 기록은 분리. R05 동일 대상 재조회 미확인. 영상 색인의 길이·구간 불일치 재확인 필요. | R / MULE-G05 |
| G08-1831 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / MULE-G05 |
| G08-1832 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / MULE-G05 |

<a id="page-mule-p07"></a>

> 정합성 보완: R02 별도 사례는 기존값이 채워진 폼과 저장 버튼을 뒷받침한다. 시연 글의 수정 URL이나 저장 결과는 미확인이다. [대조 근거](#보완-요청-재검토)

### MULE-P07 (page)

**판정:** 미확보 · 전체 접근·폼 완전성 미충족

수정 화면 후보 / unknown / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 기존 글 수정 진입·저장 경로 미관측; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L191); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L474); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P07; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1833 | url_or_entry | R01 및 비교 자료에서 정확 주소/진입 위치 미확인; 다른 화면 또는 보고만 있을 수 있음 | N / MULE-G04 |
| G08-1834 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | N / MULE-G04 |
| G08-1835 | input_form_completeness | 수정 폼 초기값 일부 직접 관측. 신규 폼과의 전체 필드·제약 대조는 미완료. [직접 열람](#live-form-observation) | R / MULE-G04 |
| G08-1836 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | N / MULE-G04 |

<a id="field-mule-p04-f01"></a>

### MULE-P04-F01 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

구분 / 선택 / 화면 별표; DOM required 없음 / 기타레슨·베이스레슨·드럼레슨·이론/작편곡·보컬레슨·음향/믹싱/미디·건반/피아노·교환레슨·그외; 초기 빈 값(필수선택)

근거 정확성: 구분 select id=input-category, 빈 초기값 필수선택 및 9개 옵션, UI 별표; DOM required=null; 미입증: 서버 필수 및 실제 wire

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 구분 select id=input-category, 빈 초기값 필수선택 및 9개 옵션, UI 별표; DOM required=null | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 구분 select id=input-category, 빈 초기값 필수선택 및 9개 옵션, UI 별표; DOM required=null | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 구분; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/0; name_type_signature_match=예; requirement_source_text=화면 별표; DOM required 속성 없음; requirement_local_text=화면 별표; DOM required 없음; requirement_text_difference=예; constraint_source_text=기타레슨·베이스레슨·드럼레슨·이론/작편곡·보컬레슨·음향/믹싱/미디·건반/피아노·교환레슨·그외; constraint_local_text=기타레슨·베이스레슨·드럼레슨·이론/작편곡·보컬레슨·음향/믹싱/미디·건반/피아노·교환레슨·그외; 초기 빈 값(필수선택); constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1837 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1838 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM id=input-category; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1839 | 필드별 원천/제약 적절성 | 서버 필수 및 실제 wire | R / MULE-G02 |

<a id="field-mule-p04-f02"></a>

### MULE-P04-F02 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

지역 / 선택 / 선택 / 무관·서울·광주·대구·대전·부산·울산·인천·경기·강원·경남·경북·전남·전북·충남·충북·제주; 세종 없음; 기본 무관

근거 정확성: 지역 select, 무관+16개 지명(세종 없음), UI 기본 무관; 미입증: 서버 선택 허용

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 지역 select, 무관+16개 지명(세종 없음), UI 기본 무관 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 지역 select, 무관+16개 지명(세종 없음), UI 기본 무관 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 지역; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/1; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=DOM 선택지 17개(무관+16개 시·도, 세종 없음); 실제 서버 허용 미확인; constraint_local_text=무관·서울·광주·대구·대전·부산·울산·인천·경기·강원·경남·경북·전남·전북·충남·충북·제주; 세종 없음; 기본 무관; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1840 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1841 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / MULE-G02 |
| G08-1842 | 필드별 원천/제약 적절성 | 서버 선택 허용 | R / MULE-G02 |

<a id="field-mule-p04-f03"></a>

### MULE-P04-F03 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

주소 / 주소 검색 / 선택 / 등록 시 지도 표시 안내; 결과 반영/저장 미확인

근거 정확성: 주소 text, 지도 표시 안내와 주소검색 버튼; 미입증: 실제 주소 선택·저장/위경도

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 주소 text, 지도 표시 안내와 주소검색 버튼 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 주소 text, 지도 표시 안내와 주소검색 버튼 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 주소; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/2; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=등록 시 지도 표시 안내; constraint_local_text=등록 시 지도 표시 안내; 결과 반영/저장 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1843 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1844 | constraint_detail | 등록 시 지도 표시 안내; 결과 반영/저장 미확인 | R / MULE-G02 |
| G08-1845 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / MULE-G02 |
| G08-1846 | 필드별 원천/제약 적절성 | 실제 주소 선택·저장/위경도 | R / MULE-G02 |

<a id="field-mule-p04-f04"></a>

### MULE-P04-F04 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

홈페이지 / URL / 선택 / 프로토콜 포함 전체 경로

근거 정확성: 홈페이지 text, http:// 포함 전체 경로 안내; 미입증: 프로토콜 검증·서버 수락

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 홈페이지 text, http:// 포함 전체 경로 안내 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 홈페이지 text, http:// 포함 전체 경로 안내 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 홈페이지; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1847 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1848 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / MULE-G02 |
| G08-1849 | 필드별 원천/제약 적절성 | 프로토콜 검증·서버 수락 | R / MULE-G02 |

<a id="field-mule-p04-f05"></a>

### MULE-P04-F05 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

전화번호 / 문자열 / 선택 / 9~11자리, 0504 안심번호 불가 JS 보고; 서버 검증 및 비노출 효과 미확인

근거 정확성: 전화번호 tel id=input-sell-tel, 예시 표시; 미입증: 9~11자리 등 JS/서버 길이 미확인

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 전화번호 tel id=input-sell-tel, 예시 표시 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 전화번호 tel id=input-sell-tel, 예시 표시 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 전화번호; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/4; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=9~11자리, 0504 안심번호 불가 JS 보고; constraint_local_text=9~11자리, 0504 안심번호 불가 JS 보고; 서버 검증 및 비노출 효과 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1850 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1851 | constraint_detail | 9~11자리, 0504 안심번호 불가 JS 보고; 서버 검증 및 비노출 효과 미확인 | R / MULE-G02 |
| G08-1852 | 필드별 원천/제약 적절성 | 9~11자리 등 JS/서버 길이 미확인 | R / MULE-G02 |

<a id="field-mule-p04-f06"></a>

### MULE-P04-F06 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

팩스 / 문자열 / 선택 / 전화/팩스 각각 적용 규칙 재확인

근거 정확성: 팩스 tel, 예시 표시; 미입증: JS/서버 형식

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 팩스 tel, 예시 표시 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 팩스 tel, 예시 표시 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 팩스; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/5; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=전화/팩스 규칙 각각 적용 재확인; constraint_local_text=전화/팩스 각각 적용 규칙 재확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1853 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1854 | constraint_detail | 전화/팩스 각각 적용 규칙 재확인 | R / MULE-G02 |
| G08-1855 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / MULE-G02 |
| G08-1856 | 필드별 원천/제약 적절성 | JS/서버 형식 | R / MULE-G02 |

<a id="field-mule-p04-f07"></a>

### MULE-P04-F07 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

수강료 / 숫자 / 미확인 / DOM min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 공란/서버 집행 미확인

근거 정확성: 수강료 number, min=0 step=1000 max=null, 원 단위 안내; 미입증: 실제 가격 범위/정수 검증 및 저장

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 수강료 number, min=0 step=1000 max=null, 원 단위 안내 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 수강료 number, min=0 step=1000 max=null, 원 단위 안내 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 수강료; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/6; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=DOM type=number, min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 서버 집행 미확인; constraint_local_text=DOM min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 공란/서버 집행 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1857 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1858 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / MULE-G02 |
| G08-1859 | constraint_detail | DOM min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 공란/서버 집행 미확인 | R / MULE-G02 |
| G08-1860 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM input type=number; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1861 | 필드별 원천/제약 적절성 | 실제 가격 범위/정수 검증 및 저장 | R / MULE-G02 |

<a id="field-mule-p04-f08"></a>

### MULE-P04-F08 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

메인사진 / 파일 / 선택 / 프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내; accept 없음 보고, 파일 규격 미확인

근거 정확성: 메인사진 file id=input-main-img, 프리미엄/메인용 표시; 미입증: 파일 용량/형식/실제 업로드

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 메인사진 file id=input-main-img, 프리미엄/메인용 표시 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 메인사진 file id=input-main-img, 프리미엄/메인용 표시 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 메인사진; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/7; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내; constraint_local_text=프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내; accept 없음 보고, 파일 규격 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1862 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1863 | constraint_detail | 프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내; accept 없음 보고, 파일 규격 미확인 | R / MULE-G02 |
| G08-1864 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM id=input-main-img; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1865 | 필드별 원천/제약 적절성 | 파일 용량/형식/실제 업로드 | R / MULE-G02 |

<a id="field-mule-p04-f09"></a>

### MULE-P04-F09 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

사운드클라우드 / URL / 선택 / 전체 경로 안내; 형식·삽입 결과 미확인

근거 정확성: 사운드클라우드 text, 전체 URL 안내; 미입증: 실제 URL 검증

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 사운드클라우드 text, 전체 URL 안내 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 사운드클라우드 text, 전체 URL 안내 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 사운드클라우드; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/8; name_type_signature_match=예; requirement_source_text=선택; requirement_local_text=선택; requirement_text_difference=아니오; constraint_source_text=전체 경로 안내; constraint_local_text=전체 경로 안내; 형식·삽입 결과 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1866 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1867 | constraint_detail | 전체 경로 안내; 형식·삽입 결과 미확인 | R / MULE-G02 |
| G08-1868 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / MULE-G02 |
| G08-1869 | 필드별 원천/제약 적절성 | 실제 URL 검증 | R / MULE-G02 |

<a id="field-mule-p04-f10"></a>

### MULE-P04-F10 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

제목 / 문자열 / 화면 별표; DOM required/maxlength 없음 / 길이 및 서버 제약 미확인

근거 정확성: 제목 text id=input-title, UI 별표, DOM required/maxlength=null; 미입증: 제목 길이·서버 필수

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 제목 text id=input-title, UI 별표, DOM required/maxlength=null | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 제목 text id=input-title, UI 별표, DOM required/maxlength=null | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 제목; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/9; name_type_signature_match=예; requirement_source_text=화면 별표; DOM required/maxlength 속성 없음; requirement_local_text=화면 별표; DOM required/maxlength 없음; requirement_text_difference=예; constraint_source_text=길이 및 서버 제약 미확인; constraint_local_text=길이 및 서버 제약 미확인; constraint_text_difference=아니오; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1870 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1871 | constraint_detail | 길이 및 서버 제약 미확인 | R / MULE-G02 |
| G08-1872 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM id=input-title; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1873 | 필드별 원천/제약 적절성 | 제목 길이·서버 필수 | R / MULE-G02 |

<a id="field-mule-p04-f11"></a>

### MULE-P04-F11 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

본문 / HTML / 미확인 / 외부 이미지 주소 금지 JS 보고; 길이/첨부 미확인

근거 정확성: 본문 textarea 및 에디터 화면; 미입증: 에디터 내부 contenteditable·길이/서버 필수

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-002](../SOURCE_INDEX.md#source-raw-002) | M11 | 본문 textarea 및 에디터 화면 | 전체 DOM/HTML·실제 저장·서버 검증 없음; 약관 체크·주소검색 하위 폼 미포함 |
| [RAW-005](../SOURCE_INDEX.md#source-raw-005) | M11 | 본문 textarea 및 에디터 화면 | 하단 약관·저장·주소검색 팝업 자체 미확인 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 본문; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-03

원문 문구 대조: source=S23; pointer=/관측사실/화면/개인레슨 글 작성하기/입력폼/10; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=외부 이미지 주소 금지 JS 보고; constraint_local_text=외부 이미지 주소 금지 JS 보고; 길이/첨부 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1874 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1875 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / MULE-G02 |
| G08-1876 | constraint_detail | 외부 이미지 주소 금지 JS 보고; 길이/첨부 미확인 | R / MULE-G02 |
| G08-1877 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM contenteditable=true role=textbox; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1878 | 필드별 원천/제약 적절성 | 에디터 내부 contenteditable·길이/서버 필수 | R / MULE-G02 |

<a id="field-mule-p04-f12"></a>

### MULE-P04-F12 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

약관 동의 / 체크 / 화면 필수 / 미동의 거부 실제 결과 미확인

근거 정확성: 기존 화면/JS 보고에서 약관 동의 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 개인레슨 글 작성하기, 입력폼, 약관 동의; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L302-L313); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 뮬, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1879 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1880 | constraint_detail | 미동의 거부 실제 결과 미확인 | R / MULE-G02 |
| G08-1881 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. R05 사용자 정의 div.check-box; 실제 쓰기 키 미확인 | D / MULE-G02 |
| G08-1882 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / MULE-G02 |

<a id="field-mule-p04-1-f01"></a>

### MULE-P04.1-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

도로명주소·건물명 / 문자열 / 미확인 / 검색 조건/결과 선택 후 반영 미확인

근거 정확성: 기존 R05 Elements/행동 보고; 스크린샷 X 유지에서 도로명주소·건물명 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 화면, 주소검색, 입력폼, 도로명주소·건물명; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1883 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / MULE-G02 |
| G08-1884 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / MULE-G02 |
| G08-1885 | constraint_detail | 검색 조건/결과 선택 후 반영 미확인 | R / MULE-G02 |
| G08-1886 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / MULE-G02 |

<a id="cross-field-mule-p04-cross-rule-1"></a>

### MULE-P04#cross_rule:1 (cross_field)

**판정:** 직접 근거(일부 속성; 이전 직접 판독 연결 보강) · 대표 분기·전체 제약 미확정

별표와 DOM required 미표시는 구분; 메인사진 없으면 본문 첫 이미지 사용 안내; 서버 적용 미확인

근거 정확성: 기존 복합 관측: 별표와 DOM required 미표시는 구분; 메인사진 없으면 본문 첫 이미지 사용 안내; 서버 적용 미확인; 관련 페이지 자료·보고의 범위이며 조건별 원천 전수 미판독.

정의 정합성: 복합 주장/페이지 연결 확인; 조합 전수 또는 서버 강제 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

REF07 발견: V07-07

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1887 | 조건 조합 및 실제 효과 | 동일 계정/대상에서 조건 전후·전체 분기 및 실제 저장/서버 집행 미확인; 단일 상태·분석 기록만으로 일반화하지 않음. | R / MULE-G02 |

<a id="transition-mule-t001"></a>

### MULE-T001 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

MULE-P01 → MULE-P03 / 개인레슨 메뉴 선택 / candidate / 목록 진입 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L182); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L465); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P01; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=324; page_id=MULE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=339; page_id=MULE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P01; lines=2308, 2330; scope=개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [MS1][src-144] / [F][src-009]; 이전 참조: [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 홈 출발→개인레슨 연속 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1888 | 홈부터 목록 연속 경로 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G01 |
| G08-1889 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G01 |

<a id="action-mule-a001"></a>

### MULE-A001 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

개인레슨 메뉴 선택 / 기존 로그인 홈·개인레슨 메뉴 표시 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L182); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L465); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P01; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=324; page_id=MULE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=339; page_id=MULE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P01; lines=2308, 2330; scope=개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [MS1][src-144] / [F][src-009]; 이전 참조: [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 홈 출발→개인레슨 연속 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1890 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G01 |
| G08-1891 | 홈부터 목록 연속 경로 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G01 |

<a id="transition-mule-t002"></a>

### MULE-T002 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

MULE-P02 → None / 로그인·작업 복귀 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 로그인·인증 만료 후 복귀 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L183); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L466); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P02; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=325; page_id=MULE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=340; page_id=MULE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P02; lines=2331, 2353; scope=로그인·인증 만료 후 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01M][src-145]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1892 | 인증/복귀 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G01 |
| G08-1893 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G01 |

<a id="action-mule-a002"></a>

### MULE-A002 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

로그인·작업 복귀 / 비로그인/만료 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 로그인·인증 만료 후 복귀 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L183); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L466); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P02; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=325; page_id=MULE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=340; page_id=MULE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P02; lines=2331, 2353; scope=로그인·인증 만료 후 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01M][src-145]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1894 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G01 |
| G08-1895 | 인증/복귀 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G01 |

<a id="transition-mule-t003"></a>

### MULE-T003 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P03 → MULE-P04 / 글쓰기 / report / 개인레슨 작성 폼

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 개인레슨 목록 → 글쓰기 진입 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1896 | 신규 계정 권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1897 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a003"></a>

### MULE-A003 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

글쓰기 / R05 기존 로그인 회원 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 개인레슨 목록 → 글쓰기 진입 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1898 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1899 | 신규 계정 권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t004"></a>

### MULE-T004 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P04 → MULE-P04 / 구분·지역·내용·가격 등 입력 및 약관 동의 / report / 작성값 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1900 | 서버 허용·필수 전체 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1901 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a004"></a>

### MULE-A004 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

구분·지역·내용·가격 등 입력 및 약관 동의 / M5/R04 별도 새 글 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1902 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1903 | 서버 허용·필수 전체 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t005"></a>

### MULE-T005 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P04 → MULE-P04.1 / 주소검색 열기 / report / 검색·취소 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1904 | 원본 주소 팝업 캡처 미확보 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1905 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a005"></a>

### MULE-A005 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

주소검색 열기 / R05 12/11 읽기 전용 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1906 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1907 | 원본 주소 팝업 캡처 미확보 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t006"></a>

### MULE-T006 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P04.1 → MULE-P04 / 취소 / report / 원래 주소검색 버튼 상태

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 주소검색 열기→취소→원래 안내 복귀 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1908 | 실제 주소 선택 및 반영 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1909 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a006"></a>

### MULE-A006 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

취소 / R05 검색 창 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 주소검색 열기→취소→원래 안내 복귀 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1910 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1911 | 실제 주소 선택 및 반영 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t007"></a>

### MULE-T007 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

MULE-P04.1 → None / 주소 검색·결과 선택 / gap / 반영 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 주소검색 열기→취소→원래 안내 복귀 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1912 | 저장 및 지도 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G02 |
| G08-1913 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G02 |

<a id="action-mule-a007"></a>

### MULE-A007 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

주소 검색·결과 선택 / 실제 선택 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 주소검색 열기→취소→원래 안내 복귀 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L186); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L469); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=328; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=343; page_id=MULE-P04.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1914 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G02 |
| G08-1915 | 저장 및 지도 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G02 |

<a id="transition-mule-t008"></a>

### MULE-T008 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P04 → MULE-P05 / 입력·약관 동의 후 저장 / report / 프리미엄 안내

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1916 | 쓰기 원문·ID 발급 시점 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1917 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a008"></a>

### MULE-A008 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

입력·약관 동의 후 저장 / M5/R04 무료 게시 별도 사례 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L185); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L468); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=327; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=342; page_id=MULE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1918 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1919 | 쓰기 원문·ID 발급 시점 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t009"></a>

> 정합성 보완: 무료 선택 이후 목록과 상세가 보인다. 첫 도착 화면과 URL은 미확인이다. [대조 근거](#보완-요청-재검토)

### MULE-T009 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P05 → MULE-P06 / 유료서비스 이용안함 / report / 작성한 글 상세 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1920 | 유료 분기 및 실제 비용 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |
| G08-1921 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |

<a id="action-mule-a009"></a>

### MULE-A009 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

유료서비스 이용안함 / M5 무료 분기 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1922 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G02 |
| G08-1923 | 유료 분기 및 실제 비용 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G02 |

<a id="transition-mule-t010"></a>

### MULE-T010 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

MULE-P05 → None / 결제하기 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1924 | 유료 결제 미실행, 실행 금지 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G03 |
| G08-1925 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G03 |

<a id="action-mule-a010"></a>

### MULE-A010 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

결제하기 / 유료 안내 1주 5,500원 사례 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L187); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L470); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=329; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=344; page_id=MULE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; operation_id=MULE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1926 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G03 |
| G08-1927 | 유료 결제 미실행, 실행 금지 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G03 |

<a id="transition-mule-t011"></a>

### MULE-T011 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P03 → MULE-P06 / 대상 글 열기 / report / 상세 제목·가격 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 개인레슨 목록 → 글쓰기 진입 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1928 | 공유 주소와 상세 패턴 동일성 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G01 |
| G08-1929 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G01 |

<a id="action-mule-a011"></a>

### MULE-A011 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

대상 글 열기 / M10POST 기존 게시글 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 개인레슨 목록 → 글쓰기 진입 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1930 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G01 |
| G08-1931 | 공유 주소와 상세 패턴 동일성 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G01 |

<a id="transition-mule-t012"></a>

### MULE-T012 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06 → MULE-P03 / 개인레슨 목록 확인 / report / 같은 제목 목록 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1932 | 같은 ID 연속성/비로그인 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G01 |
| G08-1933 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G01 |

<a id="action-mule-a012"></a>

### MULE-A012 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

개인레슨 목록 확인 / M10POST 무료 게시 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1934 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G01 |
| G08-1935 | 같은 ID 연속성/비로그인 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G01 |

<a id="transition-mule-t013"></a>

### MULE-T013 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06 → MULE-P07 / 수정 버튼 클릭 / candidate / 수정 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L191); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L474); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P07; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=333; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=348; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; operation_id=MULE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1936 | 실제 클릭 및 전체 입력 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G04 |
| G08-1937 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G04 |

<a id="action-mule-a013"></a>

> 후속 확인: 기존 로그인 세션에서 본인 글 수정 폼과 상세·수정 URL의 동일 ID를 확인했다. 아래 기존 자료의 판정은 당시 범위다. 저장·재조회는 미검증이다. [직접 열람](#live-form-observation)

### MULE-A013 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

수정 버튼 클릭 / M10POST 수정 버튼 표시 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L191); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L474); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P07; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=333; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=348; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; operation_id=MULE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1938 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G04 |
| G08-1939 | 실제 클릭 및 전체 입력 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G04 |

<a id="transition-mule-t014"></a>

> 정합성 보완: R02의 수정 폼 초기값과 저장 버튼은 기록돼 있다. 변경 저장이나 재조회 결과는 미확인이다. [대조 근거](#보완-요청-재검토)

### MULE-T014 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

MULE-P07 → None / 변경 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기존 글 수정 진입·저장 경로 미관측

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L191); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L474); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P07; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=333; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=348; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; operation_id=MULE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1940 | 동일 글 재조회 및 권한 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G04 |
| G08-1941 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G04 |

<a id="action-mule-a014"></a>

> 후속 확인: 기존 로그인 세션에서 본인 글 수정 폼과 상세·수정 URL의 동일 ID를 확인했다. 아래 기존 자료의 판정은 당시 범위다. 저장·재조회는 미검증이다. [직접 열람](#live-form-observation)

### MULE-A014 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

변경 입력·저장 / 수정 화면 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기존 글 수정 진입·저장 경로 미관측 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L191); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L474); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P07; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=333; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=348; page_id=MULE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; operation_id=MULE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1942 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G04 |
| G08-1943 | 동일 글 재조회 및 권한 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G04 |

<a id="transition-mule-t015"></a>

### MULE-T015 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06 → MULE-P06.1 / 삭제 선택 / report / 포인트 차감 확인창

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1944 | 다른 대상·취소 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |
| G08-1945 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |

<a id="action-mule-a015"></a>

### MULE-A015 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

삭제 선택 / M5/M10POST 본인 무료 글 별도 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 무료 선택 후 글 상세 표시 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1946 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |
| G08-1947 | 다른 대상·취소 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |

<a id="transition-mule-t016"></a>

### MULE-T016 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06.1 → MULE-P06.2 / 삭제 확인 / report / 삭제되었습니다 안내 보고

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 삭제 확인·포인트 차감 안내 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L190); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L473); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.2; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=332; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=347; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1948 | 실제 포인트 잔액·동일 ID/원시 응답 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |
| G08-1949 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |

<a id="action-mule-a016"></a>

### MULE-A016 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

삭제 확인 / M5/M10POST 별도 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 삭제 확인·포인트 차감 안내 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L190); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L473); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.2; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=332; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=347; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1950 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |
| G08-1951 | 실제 포인트 잔액·동일 ID/원시 응답 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |

<a id="transition-mule-t017"></a>

### MULE-T017 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06.1 → MULE-P06 / 취소 / candidate / 기존 상세 유지 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 삭제 확인·포인트 차감 안내 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1952 | 취소 실행 결과 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G05 |
| G08-1953 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G05 |

<a id="action-mule-a017"></a>

### MULE-A017 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

취소 / 확인창 취소 버튼 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 삭제 확인·포인트 차감 안내 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L189); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L472); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=331; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=346; page_id=MULE-P06.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L188); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L471); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=330; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=345; page_id=MULE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1954 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / MULE-G05 |
| G08-1955 | 취소 실행 결과 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / MULE-G05 |

<a id="transition-mule-t018"></a>

> 정합성 보완: 삭제 후 개인레슨 목록의 화면 범위만 대조한다. 같은 상세 주소의 부재 안내는 T016에 둔다. [대조 근거](#보완-요청-재검토)

### MULE-T018 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

MULE-P06.2 → MULE-P03 / 목록 복귀·기존 주소 재조회 / report / 글 없음 안내/목록 기록

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 삭제 후 글 없음 안내 및 목록 복귀 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L190); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L473); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.2; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=332; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=347; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1956 | 동일 주소와 목록 위치 연속 검증 미완 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |
| G08-1957 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |

<a id="action-mule-a018"></a>

### MULE-A018 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

목록 복귀·기존 주소 재조회 / M10POST / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 삭제 후 글 없음 안내 및 목록 복귀 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L190); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L473); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P06.2; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=332; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=347; page_id=MULE-P06.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L184); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L467); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=MULE-P03; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=326; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=341; page_id=MULE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; operation_id=MULE-D; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; operation_id=MULE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1958 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / MULE-G05 |
| G08-1959 | 동일 주소와 목록 위치 연속 검증 미완 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / MULE-G05 |

<a id="result-mule-c-res01"></a>

### MULE-C-RES01 (result)

**판정:** 간접 근거 · 동일 대상·실제 효과·지속성 전체 미충족

무료 개인레슨 게시 / 한정 결과 기록 / M01 목록, M02 상세 동일 제목/지역/240,000원 및 공유주소 기록. R05 무료 분기 뒤 상세 보고.

근거 정확성: M01 목록, M02 상세 동일 제목/지역/240,000원 및 공유주소 기록. R05 무료 분기 뒤 상세 보고. / 프리미엄 안내 페이지 도달만으로 무료 게시 성공 불가. / 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 업무, 등록; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=MULE-C; transition_refs=MULE-T008, MULE-T009, MULE-T012; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; role=earlier R03 case and source links, not new raw review; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:07~01:02 (기존 구간표); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213-L218)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1960 | 동일 글 ID 연속 및 canonical/공유 URL 관계, 공개 접근 조건 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / MULE-G02 |
| G08-1961 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외 | R / MULE-G02 |

<a id="result-mule-c-res02"></a>

### MULE-C-RES02 (result)

**판정:** 미확보 · 동일 대상·실제 효과·지속성 전체 미충족

유료 프리미엄 등록 / 미관측 / 1주 5,500원 안내 사례; 실제 유료 결제 미관측.

근거 정확성: 1주 5,500원 안내 사례; 실제 유료 결제 미관측. / 무료 상세 게시 및 가격 안내는 결제 완료 아님. / 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 업무, 등록; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=MULE-C; transition_refs=MULE-T010; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; role=earlier R03 case and source links, not new raw review; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:07~01:02 (기존 구간표); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213-L218)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1962 | 유료 결제 조건·결과·노출·환불/포인트 영향 미확인; 범위 결정 필요. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | N / MULE-G03 |
| G08-1963 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외 | N / MULE-G03 |

<a id="result-mule-r-res01"></a>

### MULE-R-RES01 (result)

**판정:** 간접 근거 · 동일 대상·실제 효과·지속성 전체 미충족

개인레슨 목록 및 상세 조회 / 한정 결과 기록 / M01/M02 제목 및 수강료, 공유주소 기록.

근거 정확성: M01/M02 제목 및 수강료, 공유주소 기록. / 목록 순번을 글 ID로 간주하거나 필터 결과를 전체 조회로 간주 금지. / 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 업무, 조회; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=MULE-R; transition_refs=MULE-T011, MULE-T012; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; role=earlier R03 case and source links, not new raw review; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~01:02 (기존 구간표); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1964 | 비로그인 조회 및 두 주소 패턴 관계·원시 GET 미확보. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / MULE-G01 |
| G08-1965 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록; 원시 목록/상세 GET 미확보; R05 제외 | R / MULE-G01 |

<a id="result-mule-u-res01"></a>

> 후속 확인: 기존 로그인 세션에서 본인 글 수정 폼과 상세·수정 URL의 동일 ID를 확인했다. 아래 기존 자료의 판정은 당시 범위다. 저장·재조회는 미검증이다. [직접 열람](#live-form-observation)

### MULE-U-RES01 (result)

**판정:** 일부 확인 · 동일 대상·실제 효과·지속성 전체 미충족

기존 개인레슨 게시글 수정 / 버튼·구조만 / 수정 버튼 후보 외 수정 폼·저장·변경 결과 없음.

근거 정확성: 수정 버튼 후보 외 수정 폼·저장·변경 결과 없음. / 신규 글 재등록을 기존 글 수정 성공으로 판단 금지. / 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 업무, 수정; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=MULE-U; transition_refs=MULE-T013, MULE-T014; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; role=earlier R03 case and source links, not new raw review; [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1966 | 수정 화면·권한·기존 값 복원 및 저장 미관측. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | N / MULE-G04 |
| G08-1967 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행; 수정 요청/응답 없음 | R / MULE-G04 |

<a id="result-mule-d-res01"></a>

### MULE-D-RES01 (result)

**판정:** 일부 확인 · 동일 대상·실제 효과·지속성 전체 미충족

본인 게시글 삭제 및 부가 효과 확인 / 부분 근거 / M04 존재하지 않는 글 화면; M05 다른 스크롤 범위; 삭제 메시지·차감 안내 보고.

근거 정확성: M04 존재하지 않는 글 화면; M05 다른 스크롤 범위; 삭제 메시지·차감 안내 보고. / 다른 글의 오류 또는 목록 일부 부재만으로 삭제 확정 금지; 포인트 실제 차감 미확인. / M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S23](../SOURCE_INDEX.md#source-s23) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/mule.json); record_path=관측사실, 업무, 삭제; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=MULE-D; transition_refs=MULE-T015, MULE-T016, MULE-T018; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; role=earlier R03 case and source links, not new raw review; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png) / [M04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/10_restore_verified_post_url.png) / [M05](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/09_restore_verified_list.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 01:02~01:28 (기존 구간표); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217-L218); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

REF07 발견: V07-08, V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1968 | M04 주소/ID 없음, 동일 목록 범위 비교 불가 및 실제 포인트 잔액 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / MULE-G05 |
| G08-1969 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만; 쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인 | R / MULE-G05 |

<a id="workflow-mule-c"></a>

### MULE-C (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

개인레슨 신규 게시글(무료 게시 사례) / M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소

근거 정확성: M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소 / 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:07~01:02 (기존 구간표); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213-L218)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04.1; lines=2400, 2422; scope=주소검색 열기→취소→원래 안내 복귀 기록; case=사례: M5 / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [R03 L215][src-153] / [MS1][src-144]; 이전 참조: [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L215), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png); STEP03 전이(변경 없음): △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1970 | 기존 공백 | 프리미엄 유료 분기, 작성자 로그인과 별개 공개 접근, 동일 ID 전체 기록/오류 처리 | R / MULE-G02 |
| G08-1971 | 업무 완료 및 사례 결합 금지 | 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외 | R / MULE-G02 |

<a id="crud-result-summary-mule-c"></a>

### MULE-C (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

개인레슨 신규 게시글(무료 게시 사례) / M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소

근거 정확성: M01 목록 시연 제목, M02 상세 같은 제목/지역/240,000원 및 공유주소 / 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=283; line_end=298; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:07~01:02 (기존 구간표); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213-L218)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P04; lines=2377, 2399; scope=12/11 직접 주소 이동한 새 글 폼; 로그아웃 표시·구분 필수·지역 무관·가격/주소 검색 표시; case=사례: M11 / D · 업무: C · 조건: 로그인(로그아웃 표시) / 기존 로그인 회원; 가입 시점 미확인 / 글쓰기 접근; 준비 항목 미확인 / 새 글(기존 글 없음 기록) / 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음; prior_locator_text=기존 근거/구간: [MS1][src-144] / [MDOM][src-007] / [OB L6-L13](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13) / [MV2-1][src-149] 00:00~00:06.80 (색인 전체) / [MV2-2][src-150] 00:01~00:40; 이전 참조: [RAW-003](../SOURCE_INDEX.md#source-raw-003) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json#L6-L13), [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [RAW-002](../SOURCE_INDEX.md#source-raw-002) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json), [REF-afb43c088f97](../SOURCE_INDEX.md#source-ref-afb43c088f97) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-1_%EB%AE%AC_%EB%B3%B4%EC%BB%AC%EB%A0%88%EC%8A%A8_%EB%B6%84%EB%A5%98_%EC%84%A0%ED%83%9D.mp4), [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4); STEP03 전이(변경 없음): △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P05; lines=2423, 2445; scope=작성 저장 → 프리미엄 안내 → 유료서비스 이용안함 → 상세 보고; case=사례: M5POST / T · 업무: C · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:41~00:55 / [R03 L217][src-154] / [M10V][src-155] 00:40; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4); STEP03 전이(변경 없음): △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1972 | 업무 결과 동일 대상/상위 기준 | 시연 제목 일치, M02 /m/lesson/{id} 공유 ID 확인; 목록 순번과 ID 동일시 금지; R04 저장 실행 시각 보고, 쓰기 원문 없음; R05 자동 Network 수집 제외; 결과 규칙은 제안으로 유지. | R / MULE-G02 |

<a id="workflow-mule-r"></a>

### MULE-R (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

개인레슨 목록/해당 게시글 상세 / M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL

근거 정확성: M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL / 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~01:02 (기존 구간표); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P01; lines=2308, 2330; scope=개인레슨 메뉴가 작성 화면 GNB에 보임; 실제 홈 출발 연속 경로 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [MS1][src-144] / [F][src-009]; 이전 참조: [RAW-005](../SOURCE_INDEX.md#source-raw-005) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 홈 출발→개인레슨 연속 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1973 | 기존 공백 | 비로그인 조회, 정확한 canonical URL과 공유 URL 관계 확인 | R / MULE-G01 |
| G08-1974 | 업무 완료 및 사례 결합 금지 | 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록; 원시 목록/상세 GET 미확보; R05 제외 | R / MULE-G01 |

<a id="crud-result-summary-mule-r"></a>

### MULE-R (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

개인레슨 목록/해당 게시글 상세 / M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL

근거 정확성: M01 목록과 M02 상세 시연 제목, 수강료 및 공유 URL / 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=298; line_end=313; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~01:02 (기존 구간표); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1975 | 업무 결과 동일 대상/상위 기준 | 목록 제목과 상세 제목 일치, 상세 객체 ID는 가려 기록; 원시 목록/상세 GET 미확보; R05 제외; 결과 규칙은 제안으로 유지. | R / MULE-G01 |

<a id="workflow-mule-u"></a>

### MULE-U (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 개인레슨 게시글 수정 / 수정 화면/저장/변경값 재조회 없음

근거 정확성: 수정 화면/저장/변경값 재조회 없음 / 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1976 | 기존 공백 | 수정 화면 진입, 폼·권한·제약, 동일 ID 변경값 재조회 | R / MULE-G04 |
| G08-1977 | 업무 완료 및 사례 결합 금지 | 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행; 수정 요청/응답 없음 | R / MULE-G04 |

<a id="crud-result-summary-mule-u"></a>

### MULE-U (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 개인레슨 게시글 수정 / 수정 화면/저장/변경값 재조회 없음

근거 정확성: 수정 화면/저장/변경값 재조회 없음 / 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=313; line_end=328; [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L293-L300)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P07; lines=2517, 2539; scope=기존 글 수정 진입·저장 경로 미관측; case=사례: U / U · 업무: U · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01M][src-145] / [F][src-009]; 이전 참조: [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — M03 수정 버튼 존재; 수정 화면/저장 미관측
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1978 | 업무 결과 동일 대상/상위 기준 | 기존 글 상세에 버튼이 있으나 수정 대상 연결 미실행; 수정 요청/응답 없음; 결과 규칙은 제안으로 유지. | R / MULE-G04 |

<a id="workflow-mule-d"></a>

### MULE-D (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

본인 게시글 삭제 / M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치)

근거 정확성: M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치) / M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png) / [M04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/10_restore_verified_post_url.png) / [M05](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/09_restore_verified_list.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 01:02~01:28 (기존 구간표); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217-L218); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1979 | 기존 공백 | 동일 글 주소/영상 시간 연결, 목록 위치 재대조, 실제 차감. 삭제 실패 재시도 조건 | R / MULE-G05 |
| G08-1980 | 업무 완료 및 사례 결합 금지 | M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만; 쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인 | R / MULE-G05 |

<a id="crud-result-summary-mule-d"></a>

### MULE-D (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

본인 게시글 삭제 / M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치)

근거 정확성: M04 존재하지 않는 글 화면 직접 확인. M05는 상단 목록(다른 스크롤 위치) / M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=328; line_end=343; [M01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/06_result_lesson_list.png) / [M02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/07_result_post_view.png) / [M03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/08_delete_button.png) / [M04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/10_restore_verified_post_url.png) / [M05](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/mule-mvp-20261210/09_restore_verified_list.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 01:02~01:28 (기존 구간표); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217-L218); [R04 뮬 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L77-L85)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06; lines=2446, 2468; scope=무료 선택 후 글 상세 표시 보고; case=사례: M5POST / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 00:51~00:55 / [M10V][src-155] 00:56 / [R03 L217][src-154]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L217); STEP03 전이(변경 없음): △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.1; lines=2469, 2491; scope=삭제 확인·포인트 차감 안내 보고; case=사례: M5POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 게시/삭제 접근 기록; 인증·준비 미확인 / 신규 시연 글, 무료 게시 분기(보고) / 프리미엄 안내; 유료 결제 없음; 차감 안내; prior_locator_text=기존 근거/구간: [MV2-2][src-150] 01:03~01:09 / [M10V][src-155] 01:05 / [R03 L218][src-158]; 이전 참조: [REF-af43cd72d273](../SOURCE_INDEX.md#source-ref-af43cd72d273) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/2-2_%EB%AE%AC_%EC%9E%91%EC%84%B1_%EC%A0%80%EC%9E%A5_%EB%AC%B4%EB%A3%8C_%EA%B2%8C%EC%8B%9C%EC%99%80_%EC%82%AD%EC%A0%9C.mp4), [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L218); STEP03 전이(변경 없음): △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P06.2; lines=2492, 2516; scope=삭제 후 글 없음 안내 및 목록 복귀 기록; case=사례: M10POST / T · 업무: D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한; 기타 준비 미확인 / 신규 시연 글 삭제 후 조회(보고) / 포인트 안내; 정확 대상 확인 STEP03; prior_locator_text=기존 근거/구간: [M10V][src-155] 01:19 / [R03REF][src-033] / [R01M][src-145]; 이전 참조: [REF-f6f92b0ec2fd](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%EB%AE%AC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-41ac85b8ae03](../SOURCE_INDEX.md#source-ref-41ac85b8ae03) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/mule.json); STEP03 전이(변경 없음): △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=MULE-P03; lines=2354, 2376; scope=개인레슨 목록 → 글쓰기 진입 보고; case=사례: M5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 회원 계정; 신규 여부 미확인 / 글쓰기 권한 관측; 인증·준비 항목 미확인 / 새 글 작성 세션; 시작시 본인 글 없음 보고 / 개인레슨, 보컬레슨; prior_locator_text=기존 근거/구간: [MV1-1][src-146] 00:00~00:29.50 (색인 전체) / [MV1-2][src-147] 00:00~00:02.70 (색인 전체) / [R03 L213][src-148]; 이전 참조: [REF-7556327f615e](../SOURCE_INDEX.md#source-ref-7556327f615e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-1_%EB%AE%AC_%EA%B0%9C%EC%9D%B8%EB%A0%88%EC%8A%A8_%EA%B2%8C%EC%8B%9C%ED%8C%90_%EC%A7%84%EC%9E%85.mp4), [REF-68fdc9d70703](../SOURCE_INDEX.md#source-ref-68fdc9d70703) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%EB%AE%AC/1-2_%EB%AE%AC_%EA%B8%80%EC%93%B0%EA%B8%B0_%EC%A7%84%EC%9E%85.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L213); STEP03 전이(변경 없음): △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1981 | 업무 결과 동일 대상/상위 기준 | M04 주소창/ID 없음; M05 동일 행 범위 비교 불가. 동일 대상 재접근은 보고만; 쓰기 원문 없음; 차감 100점+추천당 50점 안내 보고, 실제 잔액 변화 미확인; 결과 규칙은 제안으로 유지. | R / MULE-G05 |

## REF07/08 후속 검토 (기존 미해결 사항)

| ID | 대상 | 해석/한계 | 후속 |
| --- | --- | --- | --- |
| V07-01 | TALING-P05, TALING-P05.1, TALING-P05.2, MULE-P04 | RAW-003은 하나의 관측 파일에 독립 사례 2개. TALING은 T11AM 메뉴→오프라인→취소 및 0건만, MULE은 M11 직접 URL 진입만 사용. 같은 실행으로 취급하지 않음. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| V07-03 | MULE-P04-F01, MULE-P04-F02, MULE-P04-F03, MULE-P04-F04, MULE-P04-F05, MULE-P04-F06, MULE-P04-F07, MULE-P04-F08, MULE-P04-F09, MULE-P04-F10, MULE-P04-F11 | RAW-002는 DOM 태그/속성 및 전체 추출 옵션, RAW-005는 펼치지 않은 화면 라벨·별표·안내·기본 표시·파일 선택만; 옵션 전체/DOM id/required/number min·step은 PNG가 아닌 DOM 추출. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| V07-07 | MULE-P04#cross_rule:1 | RAW-002 DOM required=null과 RAW-005 구분/제목 별표 및 메인사진 안내가 일부 속성을 직접 지지. 본문 첫 이미지 자동 적용·서버 검증은 보고/미확인. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| V07-08 | TALING-D-RES01, TALING-T043, TALING-T044, MULE-D-RES01, HIPHOPPLAYA-D-RES01, HIPHOPLE-D-RES01 | 새 판독 6장으로 확인창·0건·존재하지 않는 글·목록 상태를 구분. 동일 ID·인과·권한·지속성은 미입증. 기존 판정 승격하지 않음. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| V07-09 | TALING-C-RES01, TALING-C-RES02, TALING-C-RES03, TALING-R-RES01, TALING-R-RES02, TALING-R-RES03, TALING-U-RES01, TALING-U-RES02, TALING-D-RES01, SOOMGO-C-RES01, SOOMGO-C-RES02, SOOMGO-R-RES01, SOOMGO-R-RES02, SOOMGO-U-RES01, SOOMGO-U-RES02, SOOMGO-U-RES03, SOOMGO-D-RES01, SOOMGO-D-RES02, PROMPIE-C-RES01, PROMPIE-C-RES02, PROMPIE-C-RES03, PROMPIE-R-RES01, PROMPIE-R-RES02, PROMPIE-U-RES01, PROMPIE-U-RES02, PROMPIE-U-RES03, PROMPIE-U-RES04, PROMPIE-D-RES01, PROMPIE-D-RES02, PROMPIE-D-RES03, MULE-C-RES01, MULE-C-RES02, MULE-R-RES01, MULE-U-RES01, MULE-D-RES01, HIPHOPPLAYA-C-RES01, HIPHOPPLAYA-C-RES02, HIPHOPPLAYA-R-RES01, HIPHOPPLAYA-U-RES01, HIPHOPPLAYA-D-RES01, HIPHOPLE-C-RES01, HIPHOPLE-C-RES02, HIPHOPLE-C-RES03, HIPHOPLE-R-RES01, HIPHOPLE-U-RES01, HIPHOPLE-D-RES01 | REF06의 46개 resolved evidence_id S20~S25 검증; REF05/06 원본은 보존. REF07은 유효 출처 ID 참조. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| J08-19 | MULE-T006, MULE-T007 | followup_id=J08-19; category=REF07 인접 전이 점검; definition_ids=MULE-T006, MULE-T007; page_ids=MULE-P04, MULE-P04.1; packages=MULE-G02; operation_id=MULE-C; fragment=주소검색 취소 별도 읽기 사례; interpretation=상위/하위 화면 문맥 또는 별도 분기; 실제 복귀/연속 미입증; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |

### 2026-12-15 원본 재판독 — 기존 전이 ID에 근거 보강

| 기존 정의 | 재판독한 원본·구간 | 확인된 사실 | 한계 |
| --- | --- | --- | --- |
| MULE-T008, T009, T011 | [R04 영상](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd), 00:37–01:03 | 프리미엄 URL `/premium/lesson/69982326`; `유료서비스 이용안함` 선택 뒤 상세 `/bbs/info/lesson?v=v&idx=69982326`; 제목·지역·가격 표시 | 요청/응답 및 유료 분기는 미확인 |
| MULE-T012 | [목록 화면](../SOURCE_INDEX.md#source-ref-7e522424e819) | 시연 제목·작성자·작성일이 목록에 표시되고 행 번호 `53,814`가 보임 | 행 번호와 상세 URL `idx=69982326`의 매핑을 확인할 수 없어 동일 ID로 연결하지 않음 |
| MULE-T013 | [R04 영상](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd), 01:04; [상세 하단 캡처](../SOURCE_INDEX.md#source-ref-eed8017140b2) | 같은 상세 화면에 `수정` 버튼 표시 | 수정 클릭·편집 URL·폼·저장 미관측 |
| MULE-T015, T016, T018 | [R04 영상](../SOURCE_INDEX.md#source-ref-f6f92b0ec2fd), 01:04–01:20; [삭제 후 목록](../SOURCE_INDEX.md#source-ref-2bd4ca86faea); [기존 주소 결과](../SOURCE_INDEX.md#source-ref-ff6bbd6ef803) | 확인창 포인트 차감 안내; 삭제 확인 뒤 목록 복귀; 같은 `idx=69982326` 주소에서 `존재하지 않는 글입니다` 화면 | 실제 포인트 변동·서버 상태·목록 ID 대조 미확인 |

이 재판독은 기존 R04 원본을 다시 본 결과다. 위 UI 경로·화면은 직접 확인했지만 서버 반영·지속성은 증명하지 않는다. 기존 G08 공백과 CRUD 판정은 승격하지 않았다.

R05 교차검토 보고는 뮬 분할 영상에서 저장 후 프리미엄 안내, 무료 선택, 삭제 완료 문구를 별도 구간으로 기록한다([R05 뮬 영상 색인](../SOURCE_INDEX.md#source-ref-af43cd72d273), [R03의 R05 교차검토 정리](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb)). 이는 보고된 추가 화면 증거로 보존한다. 영상 원본 자체를 이번에 별도 재생해 확인한 것은 아니며, R04 원본에서 직접 확인한 상세/삭제 후 같은 `idx` 재조회와 구분한다. 실제 포인트 잔액은 양 자료 모두 미확인이다.


## 보완 요청 재검토

| 기존 정의 | 교차 확인 결과 | 남은 검증 | 근거 |
| --- | --- | --- | --- |
| MULE-P07 · MULE-T013 · MULE-U-RES01 | R02의 별도 본인 글 사례에서 수정 양식에 기존 항목·본문이 채워져 있고 저장 버튼이 표시됐다고 기록했다. R04 시연의 `idx=69982326`은 수정 버튼까지만 확인했다. | 수정 주소, 세부 필드 차이, 약관 재동의, 같은 ID의 변경값 저장·재조회는 미확인. R02의 공개 반영 경험은 회상이다. | [R02 MU-F17/MU-FORM/MU-U01](../../../../../artifacts/planning/lesson-registration-20261126/R02/mule-user-confirmation.json) · [R04 상세 하단](../SOURCE_INDEX.md#source-ref-eed8017140b2) |
| MULE-P04-F11 · MULE-P04-F12 | 본문 편집기의 그림 삽입에 30MB 안내, 동영상 삽입은 YouTube·Instagram·Vimeo URL 입력으로 R02가 기록했다. 신규 글 약관 동의가 별도 입력으로 표시된다. | 이미지 개수·형식·실제 크기 집행 및 수정 시 약관 재동의 미확인. 메인사진과 본문 첨부에 같은 규격을 적용할 근거가 없다. | [R02 MU-F12–F14](../../../../../artifacts/planning/lesson-registration-20261126/R02/mule-user-confirmation.json) |
| MULE-P04 · MULE-T008 | R04 네트워크 보고는 작성 한도 응답에 한도·작성 수·남은 수·안내가 포함됐다고 기록했다. R05의 로그인 사례에서는 구분·제목·약관 동의 표시가 확인된다. | 네트워크 관측이 동일 시연 등록과 연결되는지, 계정별 한도와 포인트 거래·잔액은 미확인. | [R04 공개본 §4.5](../../../../R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L442-L459) · [R05 M05](../../../../../artifacts/planning/lesson-registration-20261126/R05/mule-db-research.json) |

<a id="live-form-observation"></a>

## 로그인 세션에서 신규·수정 폼 열람 (2026-12-15)

- **준비 조건 및 경로** — 기존 로그인 세션에서 개인레슨 목록 → 글쓰기 → `https://www.mule.co.kr/bbs/info/lesson?v=w&`. 별도 본인 글은 마이뮬 → `https://www.mule.co.kr/mymule/mybbs` → 개인레슨 글 → 수정. `…`는 관측된 목록 문맥 쿼리를 줄인 표시다.
- **직접 관측** — 본인 글 상세에서 수정 선택. 상세와 수정 URL의 idx 일치 확인.
- **입력 비교와 한계** — 신규와 수정 모두 구분·지역·수강료·제목·본문 영역을 표시했다. 신규 수강료의 DOM은 min=0, step=1000이고 제목·구분은 HTML required 속성이 없었다. 신규에는 약관 동의 표시가 있었고, 수정에서는 해당 표시를 찾지 못했다. 수정 폼에는 기존 구분·제목·본문·수강료가 채워져 있었다. 수정에서 약관 검증이 면제되는지, 업로드 규격 및 저장 결과는 미확인.
- **수정 URL** — https://www.mule.co.kr/bbs/info/lesson?idx={글번호}&…&v=w.

Chrome 기존 로그인 세션에서 보이는 화면 및 필드 속성을 읽었다. 로그인 주소와 비로그인 복귀는 이번에 확인하지 못했다. 실번호·작성자명·입력값은 기록에서 생략했다. 게시·수정 저장·삭제·임시저장 복구는 실행하지 않았다.

<a id="public-browser-recheck"></a>

## 비로그인 공개 화면 재관측

- 비로그인 상태에서 글쓰기를 선택하니 같은 URL에서 아이디·비밀번호 로그인 창이 열렸다. 네이버·카카오 로그인 선택지도 표시됐다.
- 기존 시연 상세 https://www.mule.co.kr/bbs/info/lesson?v=v&idx=69982326 를 다시 열어 동일 주소에서 존재하지 않는 글 안내를 확인했다. 서버 삭제 방식이나 포인트 차감 결과는 미확인.
- 별도 브라우저에서 주소·화면만 확인했다. 로그인 제출과 글 작성·저장·삭제는 실행하지 않았다.
