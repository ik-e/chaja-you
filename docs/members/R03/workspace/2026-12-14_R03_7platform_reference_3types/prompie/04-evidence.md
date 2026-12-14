# 프람피 — 정의별 근거 연결 및 검증 상태

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

이 문서는 3종 레퍼런스의 지원 색인이다. 실제 원본 재판독이 아니라 STEP06~08에 기록된 관측 근거와 검토 상태를 보존한다. 원본과 보고·분석/색인, 화면 문맥과 속성/인과 증명을 구분한다. 고정 리비전과 원본 위치는 [공통 출처 색인](../SOURCE_INDEX.md)에 연결한다. 공백 ID의 상세 내용과 처리 분류는 아래 정의별로 제공한다.

<a id="page-prompie-p01"></a>

### PROMPIE-P01 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

대표 홈 / url_or_pattern / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L148); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L377); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01; lines=1637, 1659; scope=대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 대표 홈 출발 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1267 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G01 |
| G08-1268 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G01 |
| G08-1269 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / PROMPIE-G01 |
| G08-1270 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G01 |

<a id="page-prompie-p01-1"></a>

### PROMPIE-P01.1 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

사이드 메뉴 / entry_reference / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 내 프로필 수정 → 전문가 관리 진입 영상 색인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L149); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L378); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01.1; lines=1660, 1682; scope=내 프로필 수정 → 전문가 관리 진입 영상 색인; case=사례: P5 / T · 업무: P · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 내 프로필 수정 진입 색인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1271 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G01 |
| G08-1272 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G01 |
| G08-1273 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / PROMPIE-G01 |
| G08-1274 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G01 |

<a id="page-prompie-p02"></a>

### PROMPIE-P02 (page)

**판정:** 미확보 · 전체 접근·폼 완전성 미충족

로그인 화면 후보 / unknown / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 비로그인/만료 후 로그인 복귀 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L150); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L379); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P02; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P02; lines=1683, 1705; scope=비로그인/만료 후 로그인 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1275 | url_or_entry | R01 및 비교 자료에서 정확 주소/진입 위치 미확인; 다른 화면 또는 보고만 있을 수 있음 | N / PROMPIE-G01 |
| G08-1276 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | N / PROMPIE-G01 |
| G08-1277 | input_form_completeness | 이 페이지의 전체 입력 원본 또는 정확한 하위 화면 관측이 없어 필드 정의 불가. | R / PROMPIE-G01 |
| G08-1278 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | N / PROMPIE-G01 |

<a id="page-prompie-p03"></a>

### PROMPIE-P03 (page)

**판정:** 미확보 · 전체 접근·폼 완전성 미충족

최초 전문가 준비 화면 후보 / unknown / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 최초 전문가 등록·인증 전후 CRUD 진입 미관측; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L151); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L380); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P03; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P03; lines=1706, 1728; scope=최초 전문가 등록·인증 전후 CRUD 진입 미관측; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 최초 전문가 준비→관리 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1279 | url_or_entry | R01 및 비교 자료에서 정확 주소/진입 위치 미확인; 다른 화면 또는 보고만 있을 수 있음 | N / PROMPIE-G01 |
| G08-1280 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | N / PROMPIE-G01 |
| G08-1281 | input_form_completeness | 최초 전문가 등록 및 인증 전체 폼 미관측. | R / PROMPIE-G01 |
| G08-1282 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | N / PROMPIE-G01 |

<a id="page-prompie-p04"></a>

### PROMPIE-P04 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

전문가 프로필 / url_or_pattern / child_reference

근거 정확성: 이전 관측 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1283 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1284 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1285 | case_specific_limit | STEP05 P11 프로필 완성도 70%, 품질점수 93.1/100, 본인인증 완료 표시. P5 기존 전문가와 별개. | R / PROMPIE-G02 |
| G08-1286 | input_form_completeness | 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | R / PROMPIE-G02 |
| G08-1287 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p05"></a>

### PROMPIE-P05 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 / url_or_pattern / child_reference

근거 정확성: 이전 관측 범위: 기존 제목·활동명·주소 등 수정 진입점 조회; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1288 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1289 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1290 | case_specific_limit | 제안이력 가격 공개 설정과 레슨비용 구분. R05 GET 200은 저장 증거 아님. | R / PROMPIE-G02 |
| G08-1291 | input_form_completeness | 하위 ID의 필드 목록을 참조; 상위 독립 입력 및 전체 하위 분기 완전성 미확인. | R / PROMPIE-G02 |
| G08-1292 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p06"></a>

### PROMPIE-P06 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

프로필 제목 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 기본 정보 → 제목 수정 → 확인/저장 화면 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L154); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L383); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1293 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1294 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1295 | input_form_completeness | 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | R / PROMPIE-G02 |
| G08-1296 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p07"></a>

### PROMPIE-P07 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 하위 폼 — 활동명 / partial_candidate / partial_field_definition

근거 정확성: 이전 관측 범위: 기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L155); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L384); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1297 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G02 |
| G08-1298 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1299 | input_form_completeness | 상위 활동명 표시/수정 링크 및 하위 URL 후보뿐, 실제 하위 입력 폼 미확보. | R / PROMPIE-G02 |
| G08-1300 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p08"></a>

### PROMPIE-P08 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 하위 폼 — 주소 / partial_candidate / partial_field_definition

근거 정확성: 이전 관측 범위: 기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L156); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L385); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1301 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G02 |
| G08-1302 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1303 | input_form_completeness | 주소 표시 범위 안내뿐; 실제 주소 검색/상세주소/저장 미확인. | R / PROMPIE-G02 |
| G08-1304 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p09"></a>

### PROMPIE-P09 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 하위 폼 — 가격 정보 / partial_candidate / partial_field_definition

근거 정확성: 이전 관측 범위: 가격 공개 관련 기본정보 항목; 실제 폼 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L157); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L386); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1305 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G02 |
| G08-1306 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1307 | input_form_completeness | 제안 가격 공개 설정과 커리큘럼 가격 구분; 개별 폼 원본 미확보. | R / PROMPIE-G02 |
| G08-1308 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p10"></a>

### PROMPIE-P10 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 하위 폼 — 연령대 / partial_candidate / partial_field_definition

근거 정확성: 이전 관측 범위: 연령대 표시 설정 관련 항목; 실제 폼 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L158); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L387); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1309 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G02 |
| G08-1310 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1311 | input_form_completeness | 연령대 공개 폼 원본 및 선택지 미확인. | R / PROMPIE-G02 |
| G08-1312 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p11"></a>

### PROMPIE-P11 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

기본 정보 하위 폼 — 사진 / partial_candidate / partial_field_definition

근거 정확성: 이전 관측 범위: 사진 수정 진입점 기록; 실제 폼 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L159); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L388); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1313 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G02 |
| G08-1314 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1315 | input_form_completeness | 사진 하위 폼 원본 및 파일 규격 미확인. | R / PROMPIE-G02 |
| G08-1316 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p12"></a>

### PROMPIE-P12 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

위치 및 이동 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 의뢰인 위치/전문가 위치/온라인 선택 영역 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L160); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L389); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1317 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1318 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1319 | input_form_completeness | 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | R / PROMPIE-G02 |
| G08-1320 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p13"></a>

### PROMPIE-P13 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

전문가 소개 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 소개 편집 화면 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L161); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L390); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1321 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1322 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1323 | input_form_completeness | 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | R / PROMPIE-G02 |
| G08-1324 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p14"></a>

### PROMPIE-P14 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

이력 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 학력·이력 목록 조회와 추가 진입 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1325 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1326 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1327 | input_form_completeness | 학력·교육 이수 상세 양식 전체 미확보. | R / PROMPIE-G02 |
| G08-1328 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p14-1"></a>

### PROMPIE-P14.1 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

이력 추가·수정 양식 / entry_reference / partial_field_definition

근거 정확성: 이전 관측 범위: 경력 및 레슨지도 이력 추가 폼 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L163); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L392); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1329 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G02 |
| G08-1330 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1331 | input_form_completeness | 시작·종료 연월 범위와 종료일 없음 선택 효과 및 저장 결과 미확인. | R / PROMPIE-G02 |
| G08-1332 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p15"></a>

### PROMPIE-P15 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

제공 레슨 분야 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L164); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L393); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1333 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G03 |
| G08-1334 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G03 |
| G08-1335 | input_form_completeness | R01/R04 대분류 열거와 R05 결합 표기 차이; 실제 전체 코드 및 선택지 그룹화 미확인. | R / PROMPIE-G03 |
| G08-1336 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G03 |

<a id="page-prompie-p15-1"></a>

### PROMPIE-P15.1 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

하위 분야 체크 목록 / entry_reference / partial_field_definition

근거 정확성: 이전 관측 범위: 음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1337 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G03 |
| G08-1338 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G03 |
| G08-1339 | input_form_completeness | 음악 하위 36개 응답 수 보고만; 원문/전체 코드·상한·저장 결과 미확인. | R / PROMPIE-G03 |
| G08-1340 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G03 |

<a id="page-prompie-p16"></a>

### PROMPIE-P16 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

레슨 소개 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 레슨 소개 → 기존 커리큘럼 수정 진입 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1341 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G04 |
| G08-1342 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G04 |
| G08-1343 | case_specific_limit | 일반 레슨 소개 GET과 서비스 코드가 있는 URL 패턴 보존; 커리큘럼 생성/저장/삭제 미확인. | R / PROMPIE-G04 |
| G08-1344 | input_form_completeness | 해당 화면의 모든 입력 필드 및 조합·서버 검증을 원본 전수 대조하지 못함. | R / PROMPIE-G04 |
| G08-1345 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G04 |

<a id="page-prompie-p17"></a>

### PROMPIE-P17 (page)

**판정:** 이전 직접 기록(재판독 제한) · 전체 접근·폼 완전성 미충족

커리큘럼 수정 / entry_reference / partial_field_definition

근거 정확성: 이전 관측 범위: 기존 커리큘럼 수정 폼·가격 행 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1346 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G04 |
| G08-1347 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G04 |
| G08-1348 | case_specific_limit | 상대 경로 lesson/{id}/ 보고만, 전체 URL 미확인. | R / PROMPIE-G04 |
| G08-1349 | input_form_completeness | 물리 입력칸 17개 보고와 논리 필드 11종 차이; 반복 단계 3쌍 관측, 추가·삭제·전체 제약 및 실제 저장 미확인. | R / PROMPIE-G04 |
| G08-1350 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G04 |

<a id="page-prompie-p18"></a>

### PROMPIE-P18 (page)

**판정:** 미확보 · 전체 접근·폼 완전성 미충족

신규 커리큘럼 화면 후보 / unknown / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L168); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L397); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P18; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1351 | url_or_entry | R01 및 비교 자료에서 정확 주소/진입 위치 미확인; 다른 화면 또는 보고만 있을 수 있음 | N / PROMPIE-G04 |
| G08-1352 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | N / PROMPIE-G04 |
| G08-1353 | input_form_completeness | 신규 커리큘럼 폼 미관측; 기존 수정 폼의 제약을 그대로 적용하지 않음. | R / PROMPIE-G04 |
| G08-1354 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | N / PROMPIE-G04 |

<a id="page-prompie-p19"></a>

### PROMPIE-P19 (page)

**판정:** 직접 근거(일부 속성) · 전체 접근·폼 완전성 미충족

레슨 비용 / url_or_pattern / partial_field_definition

근거 정확성: 현재 원본에서 90분 70,000원, 시간당 환산 46,666.666,666,666,664원/시간 표시 이상, 추가/제거/저장/삭제 제어; 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 90분 70,000원, 시간당 환산 46,666.666,666,666,664원/시간 표시 이상, 추가/제거/저장/삭제 제어 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1355 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G05 |
| G08-1356 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G05 |
| G08-1357 | input_form_completeness | 가격 행 추가/제거·새 커리큘럼 컨트롤만; 가격 저장 원문 및 행 식별·환산 규칙 미확인. | R / PROMPIE-G05 |
| G08-1358 | 원천 대응/접근 조건 | 직접 자료의 특정 사례 이외 조건과 주소/부모 전이는 입증되지 않음. | R / PROMPIE-G05 |

<a id="page-prompie-p19-1"></a>

### PROMPIE-P19.1 (page)

**판정:** 직접 근거(일부 속성) · 전체 접근·폼 완전성 미충족

시간별 가격 행 / entry_reference / partial_field_definition

근거 정확성: 현재 원본에서 90분 70,000원, 시간당 환산 46,666.666,666,666,664원/시간 표시 이상, 추가/제거/저장/삭제 제어; 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 90분 70,000원, 시간당 환산 46,666.666,666,666,664원/시간 표시 이상, 추가/제거/저장/삭제 제어 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1359 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G05 |
| G08-1360 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G05 |
| G08-1361 | input_form_completeness | 90분/70,000원 환산 표시 이상 사례; 실제 서버 저장/반올림·행 추가 삭제 결과 미확인. | R / PROMPIE-G05 |
| G08-1362 | 원천 대응/접근 조건 | 직접 자료의 특정 사례 이외 조건과 주소/부모 전이는 입증되지 않음. | R / PROMPIE-G05 |

<a id="page-prompie-p19-2"></a>

### PROMPIE-P19.2 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

저장 확인 안내 후보 / entry_reference / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 가격 저장 확인창 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L171); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L400); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.2; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1363 | standalone_url_or_state_identifier | 부모/진입 위치로만 식별; 독립 URL 또는 조건별 상태 식별자 미확인. 별도 URL 필수 여부는 미확인 | R / PROMPIE-G05 |
| G08-1364 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G05 |
| G08-1365 | case_specific_limit | STEP05 실제 레슨비용 저장 완료 팝업 확인. R01 이전 부분 판정은 보존, 별도 URL 없음은 단정하지 않음. 90분 70,000원 환산 표시와 서버 저장값 분리. | R / PROMPIE-G05 |
| G08-1366 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / PROMPIE-G05 |
| G08-1367 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G05 |

<a id="page-prompie-p19-3"></a>

### PROMPIE-P19.3 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

커리큘럼 삭제 확인 후보 / partial_candidate / form_unknown_or_unobserved

근거 정확성: 이전 관측 범위: 삭제 버튼 표시 보고, 실제 확인 화면 미관측; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L172); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L401); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.3; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1368 | url_or_entry | 후보 위치, 버튼 또는 보고만; 해당 화면의 실제 주소/진입 증거 부족 | R / PROMPIE-G06 |
| G08-1369 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G06 |
| G08-1370 | input_form_completeness | 삭제 제어만; 확인창·입력 및 실제 삭제 미확인. | R / PROMPIE-G06 |
| G08-1371 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G06 |

<a id="page-prompie-p20"></a>

### PROMPIE-P20 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

FAQ / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 기존 FAQ 답변 편집 → 표시 확인 보고; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L173); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L402); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1372 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1373 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1374 | input_form_completeness | 고정 문항 전체 목록·ID 매핑 및 길이 거부 미확인; faq_id=4 한 사례만 보고. | R / PROMPIE-G02 |
| G08-1375 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p21"></a>

### PROMPIE-P21 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

포트폴리오 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L174); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L403); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1376 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1377 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1378 | input_form_completeness | 영상 링크 외 전체 포트폴리오 양식 미확인. | R / PROMPIE-G02 |
| G08-1379 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p22"></a>

### PROMPIE-P22 (page)

**판정:** 일부 확인 · 전체 접근·폼 완전성 미충족

링크 및 리뷰 / url_or_pattern / partial_field_definition

근거 정확성: 이전 관측 범위: 관리 탭·경로 기록; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L175); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L404); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1380 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G02 |
| G08-1381 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G02 |
| G08-1382 | input_form_completeness | 외부 링크/리뷰 요청 전체 양식 미확인. | R / PROMPIE-G02 |
| G08-1383 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G02 |

<a id="page-prompie-p23"></a>

### PROMPIE-P23 (page)

**판정:** 이전 직접 기록(재판독 제한) · 전체 접근·폼 완전성 미충족

공개 프로필 / url_or_pattern / no_business_form_observed_candidate

근거 정확성: 이전 관측 범위: 기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; 실제 주소/접근·조건 전수 및 독립 화면 미재판독.

정의 정합성: 주소/부모 참조 구조 확인; 실제 위치 및 접근 조건은 관측 사례 범위

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L176); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L405); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P23; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1384 | runtime_url_validation | 기존 주소 또는 패턴의 기록이며 이번 작업에서 실제 재접근·리다이렉트·대상별 유효성 검증 없음 | R / PROMPIE-G07 |
| G08-1385 | required_access_conditions | 관측 사례의 로그인·계정·준비·등록물 상태는 확보 수준별 기록; 신규·미준비·세션 만료 및 권한별 차단/허용 규칙을 전수 입증하지 못함 | R / PROMPIE-G07 |
| G08-1386 | input_form_completeness | 목록/안내/메뉴/결과 등의 관측 범위에서 별도 업무 입력 정의 없음; 검색·필터·확인 동작 또는 조건별 폼은 후속 검토. 공식 N/A 아님. | R / PROMPIE-G07 |
| G08-1387 | 원천 대응/접근 조건 | 개별 로그인·준비·등록물 상태와 실제 URL 또는 부모 전이의 일치 여부를 해당 계정·대상별 확인; 원본을 전수 재판독하지 않음. | R / PROMPIE-G07 |

<a id="field-prompie-p06-f01"></a>

### PROMPIE-P06-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

제목 / 문자열 / 미확인 / 최대 30자 안내

근거 정확성: 기존 화면/저장 보고에서 제목 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 프로필 제목, 입력폼, 제목; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L78); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교

원문 문구 대조: source=S22; pointer=/관측사실/화면/프로필 제목/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=최대 30자; constraint_local_text=최대 30자 안내; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1388 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1389 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1390 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1391 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p07-f01"></a>

### PROMPIE-P07-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

활동명 / 문자열 / 미확인 / 상세 규격 미확인; 하위 화면 후보

근거 정확성: 기존 상위 표시/수정 진입 후보에서 활동명 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 기본 정보 하위 폼, 입력폼, 활동명; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/기본 정보 하위 폼/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=상세 규격 미확인; constraint_local_text=상세 규격 미확인; 하위 화면 후보; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1392 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1393 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1394 | constraint_detail | 상세 규격 미확인; 하위 화면 후보 | R / PROMPIE-G02 |
| G08-1395 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1396 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p08-f01"></a>

### PROMPIE-P08-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

주소 / 주소 / 미확인 / 읍면동까지 표시 안내; 실제 입력 규격 미확인

근거 정확성: 기존 상위 표시/수정 진입 후보에서 주소 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 기본 정보 하위 폼, 입력폼, 주소; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/기본 정보 하위 폼/입력폼/1; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=읍면동까지 표시 안내; constraint_local_text=읍면동까지 표시 안내; 실제 입력 규격 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1397 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1398 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1399 | constraint_detail | 읍면동까지 표시 안내; 실제 입력 규격 미확인 | R / PROMPIE-G02 |
| G08-1400 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1401 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p09-f01"></a>

### PROMPIE-P09-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

제안 가격 공개 / 선택 / 미확인 / 선택 조건 미확인; 레슨 비용과 별개

근거 정확성: 기존 상위 표시/수정 진입 후보에서 제안 가격 공개 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 기본 정보 하위 폼, 입력폼, 제안 가격 공개; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분

원문 문구 대조: source=S22; pointer=/관측사실/화면/기본 정보 하위 폼/입력폼/2; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=선택 조건 미확인; constraint_local_text=선택 조건 미확인; 레슨 비용과 별개; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1402 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1403 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1404 | constraint_detail | 선택 조건 미확인; 레슨 비용과 별개 | R / PROMPIE-G02 |
| G08-1405 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1406 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p10-f01"></a>

### PROMPIE-P10-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

연령대 공개 / 선택 / 미확인 / 선택 조건 미확인

근거 정확성: 기존 상위 표시/수정 진입 후보에서 연령대 공개 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 기본 정보 하위 폼, 입력폼, 연령대 공개; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1407 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1408 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1409 | constraint_detail | 선택 조건 미확인 | R / PROMPIE-G02 |
| G08-1410 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1411 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p11-f01"></a>

### PROMPIE-P11-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

프로필 사진 / 파일 / 미확인 / 파일 규격 미확인

근거 정확성: 기존 상위 표시/수정 진입 후보에서 프로필 사진 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 기본 정보 하위 폼, 입력폼, 프로필 사진; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1412 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1413 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1414 | constraint_detail | 파일 규격 미확인 | R / PROMPIE-G02 |
| G08-1415 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1416 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p12-f01"></a>

### PROMPIE-P12-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

진행 방식 / 복수 선택 / 미확인 / 의뢰인 위치 이동/전문가 위치 방문/온라인 화상; R05 DOM 값 location_client/location_partner/location_online 보고, 저장 수락 미확인

근거 정확성: 기존 DOM 발췌 보고에서 진행 방식 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 위치 및 이동, 입력폼, 진행 방식; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L279-L285); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/위치 및 이동/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=의뢰인 위치 이동/전문가 위치 방문/온라인 화상; constraint_local_text=의뢰인 위치 이동/전문가 위치 방문/온라인 화상; R05 DOM 값 location_client/location_partner/location_online 보고, 저장 수락 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1417 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1418 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1419 | constraint_detail | 의뢰인 위치 이동/전문가 위치 방문/온라인 화상; R05 DOM 값 location_client/location_partner/location_online 보고, 저장 수락 미확인 | R / PROMPIE-G02 |
| G08-1420 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM name=travel_option; 실제 전송 미확인 | D / PROMPIE-G02 |
| G08-1421 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p12-f02"></a>

### PROMPIE-P12-F02 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

이동 거리 / 선택 / 미확인 / 5/10/25km/전국; 표시 조건·저장 미확인

근거 정확성: 기존 DOM 보고에서 이동 거리 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 위치 및 이동, 입력폼, 이동 거리; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L279-L285); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/위치 및 이동/입력폼/1; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=5/10/25km/전국; constraint_local_text=5/10/25km/전국; 표시 조건·저장 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1422 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1423 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1424 | constraint_detail | 5/10/25km/전국; 표시 조건·저장 미확인 | R / PROMPIE-G02 |
| G08-1425 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1426 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p12-f03"></a>

### PROMPIE-P12-F03 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

지역 / 주소 / 미확인 / 상세 규격 미확인

근거 정확성: 기존 화면에서 지역 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 위치 및 이동, 입력폼, 지역; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L279-L285); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1427 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1428 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1429 | constraint_detail | 상세 규격 미확인 | R / PROMPIE-G02 |
| G08-1430 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1431 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p13-f01"></a>

### PROMPIE-P13-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

소개 / 문자열 / HTML required / 50~10,000자 안내(R05); minlength/maxlength 속성 없음

근거 정확성: 기존 DOM/화면 보고에서 소개 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 전문가 소개, 입력폼, 소개; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/전문가 소개/입력폼/0; name_type_signature_match=예; requirement_source_text=HTML required; requirement_local_text=HTML required; requirement_text_difference=아니오; constraint_source_text=50~10,000자 안내(R05); 길이 속성 없음; constraint_local_text=50~10,000자 안내(R05); minlength/maxlength 속성 없음; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1432 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1433 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM textarea id=id_text name=text; 실제 저장 미확인 | D / PROMPIE-G02 |
| G08-1434 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-f01"></a>

### PROMPIE-P14-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

학력 / 목록 / 미확인 / 상세 폼 미확인

근거 정확성: 기존 화면에서 학력 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 학력; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1435 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1436 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1437 | constraint_detail | 상세 폼 미확인 | R / PROMPIE-G02 |
| G08-1438 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1439 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-f02"></a>

### PROMPIE-P14-F02 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

교육 이수 / 목록 / 미확인 / 상세 폼 미확인

근거 정확성: 기존 화면에서 교육 이수 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 교육 이수; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1440 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1441 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1442 | constraint_detail | 상세 폼 미확인 | R / PROMPIE-G02 |
| G08-1443 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1444 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-1-f01"></a>

### PROMPIE-P14.1-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

경력/레슨지도 내용 / 문자열 / 필수 표시 / 길이 미확인

근거 정확성: 기존 화면에서 경력/레슨지도 내용 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 경력/레슨지도 내용; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1445 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1446 | constraint_detail | 길이 미확인 | R / PROMPIE-G02 |
| G08-1447 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1448 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-1-f02"></a>

### PROMPIE-P14.1-F02 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

시작 연월 / 선택 / 미확인 / 범위 미확인

근거 정확성: 기존 화면에서 시작 연월 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 시작 연월; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1449 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1450 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1451 | constraint_detail | 범위 미확인 | R / PROMPIE-G02 |
| G08-1452 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1453 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-1-f03"></a>

### PROMPIE-P14.1-F03 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

종료 연월 / 선택 / 미확인 / 범위 미확인

근거 정확성: 기존 화면에서 종료 연월 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 종료 연월; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1454 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1455 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1456 | constraint_detail | 범위 미확인 | R / PROMPIE-G02 |
| G08-1457 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1458 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-1-f04"></a>

### PROMPIE-P14.1-F04 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

종료일 없음 / 체크 / 미확인 / 종료 연월 제어 미확인

근거 정확성: 기존 화면에서 종료일 없음 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 종료일 없음; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1459 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1460 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1461 | constraint_detail | 종료 연월 제어 미확인 | R / PROMPIE-G02 |
| G08-1462 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1463 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p14-1-f05"></a>

### PROMPIE-P14.1-F05 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

상세설명 / 문자열 / 미확인 / 최대 200자 안내

근거 정확성: 기존 화면에서 상세설명 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 이력, 입력폼, 상세설명; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1464 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1465 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1466 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1467 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p15-f01"></a>

### PROMPIE-P15-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

상위 카테고리 / 선택 / 미확인 / R01/R04 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목; R05 외국어·스포츠·댄스(결합 표기)·음악·예술·요리(결합 표기)·실무교육·교과목; 선택지 그룹화/코드 재확인

근거 정확성: 기존 DOM 보고; 표기 차이에서 상위 카테고리 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 제공 레슨 분야, 입력폼, 상위 카테고리; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/제공 레슨 분야/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목; constraint_local_text=R01/R04 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목; R05 외국어·스포츠·댄스(결합 표기)·음악·예술·요리(결합 표기)·실무교육·교과목; 선택지 그룹화/코드 재확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1468 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G03 |
| G08-1469 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G03 |
| G08-1470 | constraint_detail | R01/R04 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목; R05 외국어·스포츠·댄스(결합 표기)·음악·예술·요리(결합 표기)·실무교육·교과목; 선택지 그룹화/코드 재확인 | R / PROMPIE-G03 |
| G08-1471 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM select id=category_2; GET 하위 목록, 저장 키 미확인 | D / PROMPIE-G03 |
| G08-1472 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G03 |

<a id="field-prompie-p15-1-f01"></a>

### PROMPIE-P15.1-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

하위 레슨 / 복수 선택 / 미확인 / 음악 36개 응답 보고, 보컬-레슨 code; 전체 선택지·최대 개수 미확인

근거 정확성: 기존 DOM/GET 보고에서 하위 레슨 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 제공 레슨 분야, 입력폼, 하위 레슨; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

원문 문구 대조: source=S22; pointer=/관측사실/화면/제공 레슨 분야/입력폼/1; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=음악 36개 응답, 보컬-레슨 코드; 전체 선택지·최대 개수 미확인; constraint_local_text=음악 36개 응답 보고, 보컬-레슨 code; 전체 선택지·최대 개수 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1473 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G03 |
| G08-1474 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G03 |
| G08-1475 | constraint_detail | 음악 36개 응답 보고, 보컬-레슨 code; 전체 선택지·최대 개수 미확인 | R / PROMPIE-G03 |
| G08-1476 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM checkbox data-code=보컬-레슨; 저장 미확인 | D / PROMPIE-G03 |
| G08-1477 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G03 |

<a id="field-prompie-p16-f01"></a>

### PROMPIE-P16-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

레슨 소개 / 문자열 / HTML required 보고 / 50~10,000자 안내(R04)

근거 정확성: 기존 DOM/화면 보고에서 레슨 소개 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 레슨 소개, 입력폼, 레슨 소개; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L283-L284); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1478 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1479 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. DOM textarea name=text; 실제 저장 미확인 | D / PROMPIE-G04 |
| G08-1480 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f01"></a>

### PROMPIE-P17-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

커리큘럼 제목 / 문자열 / 미확인 / 관측값 10자, 한도 미확인

근거 정확성: 기존 화면/폼 보고에서 커리큘럼 제목 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완. S28 L34 17 UI칸, L89~99 수정폼 10자 제목; 신규 생성 아님.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 커리큘럼 제목; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1481 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1482 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1483 | constraint_detail | 관측값 10자, 한도 미확인 | R / PROMPIE-G04 |
| G08-1484 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f02"></a>

### PROMPIE-P17-F02 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

목적 / 문자열 / 미확인 / 자유 문장

근거 정확성: 기존 화면/폼 보고에서 목적 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 목적; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1485 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1486 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1487 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f03"></a>

### PROMPIE-P17-F03 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

수준 / 문자열 / 미확인 / 자유 문장

근거 정확성: 기존 화면/폼 보고에서 수준 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 수준; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1488 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1489 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1490 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f04"></a>

### PROMPIE-P17-F04 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

장소 / 문자열 / 미확인 / 자유 문장

근거 정확성: 기존 화면/폼 보고에서 장소 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 장소; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1491 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1492 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1493 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f05"></a>

### PROMPIE-P17-F05 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

기간/횟수 / 문자열 / 미확인 / 자유 문장

근거 정확성: 기존 화면/폼 보고에서 기간/횟수 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 기간/횟수; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1494 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1495 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1496 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f06"></a>

### PROMPIE-P17-F06 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

인원 / 단일 선택 / 미확인 / 개인/소그룹 2~4/대그룹 5명 이상

근거 정확성: 기존 화면/폼 보고에서 인원 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 인원; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1497 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1498 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1499 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f07"></a>

### PROMPIE-P17-F07 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

1회 시간 / 선택 / 미확인 / 15,30,45,60,90,120,150,180,240,300분

근거 정확성: 기존 화면/폼 보고에서 1회 시간 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 1회 시간; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1500 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1501 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1502 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f08"></a>

### PROMPIE-P17-F08 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

1회 비용 / 숫자 / 미확인 / 원 단위; 시간당 환산 표시

근거 정확성: 기존 화면/폼 보고에서 1회 비용 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 1회 비용; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1503 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1504 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1505 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G04 |
| G08-1506 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f09"></a>

### PROMPIE-P17-F09 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

레슨 설명 / 본문 / 미확인 / 한도 미확인

근거 정확성: 기존 화면/폼 보고에서 레슨 설명 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 레슨 설명; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1507 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1508 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1509 | constraint_detail | 한도 미확인 | R / PROMPIE-G04 |
| G08-1510 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G04 |
| G08-1511 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f10"></a>

### PROMPIE-P17-F10 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

단계별 제목 / 문자열 반복 / 미확인 / 3개 쌍 관측; 전체 반복 한도 미확인

근거 정확성: 기존 화면/폼 보고에서 단계별 제목 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 단계별 제목; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/커리큘럼 수정/입력폼/9; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=3개 쌍 관측; constraint_local_text=3개 쌍 관측; 전체 반복 한도 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1512 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1513 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1514 | constraint_detail | 3개 쌍 관측; 전체 반복 한도 미확인 | R / PROMPIE-G04 |
| G08-1515 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G04 |
| G08-1516 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p17-f11"></a>

### PROMPIE-P17-F11 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

단계별 설명 / 본문 반복 / 미확인 / 3개 쌍 관측; 전체 반복 한도 미확인

근거 정확성: 기존 화면/폼 보고에서 단계별 설명 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 커리큘럼 수정, 입력폼, 단계별 설명; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L89-L99); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/커리큘럼 수정/입력폼/10; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=3개 쌍 관측; constraint_local_text=3개 쌍 관측; 전체 반복 한도 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1517 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G04 |
| G08-1518 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G04 |
| G08-1519 | constraint_detail | 3개 쌍 관측; 전체 반복 한도 미확인 | R / PROMPIE-G04 |
| G08-1520 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G04 |
| G08-1521 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G04 |

<a id="field-prompie-p19-f01"></a>

### PROMPIE-P19-F01 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

커리큘럼 타이틀 / 문자열 / 미확인 / 최대 10자 DOM 보고; 커리큘럼 수정 제목과 별개

근거 정확성: 기존 커리큘럼 제목 표시 및 신규 커리큘럼 추가 제어; 미입증: 제목 입력 폼·10자 DOM은 이 이미지로 입증 불가

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 커리큘럼 제목 표시 및 신규 커리큘럼 추가 제어 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 레슨 비용, 입력폼, 커리큘럼 타이틀; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L286-L291); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/레슨 비용/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=최대 10자 DOM 보고; constraint_local_text=최대 10자 DOM 보고; 커리큘럼 수정 제목과 별개; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1522 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G05 |
| G08-1523 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G05 |
| G08-1524 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G05 |
| G08-1525 | 필드별 원천/제약 적절성 | 제목 입력 폼·10자 DOM은 이 이미지로 입증 불가 | R / PROMPIE-G05 |

<a id="field-prompie-p19-f02"></a>

### PROMPIE-P19-F02 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

참고 사항 / 문자열 / 미확인 / 최대 500자 DOM 보고

근거 정확성: 참고 사항 텍스트/영역 표시; 미입증: 500자 DOM·저장

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 참고 사항 텍스트/영역 표시 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 레슨 비용, 입력폼, 참고 사항; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L286-L291); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1526 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G05 |
| G08-1527 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G05 |
| G08-1528 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G05 |
| G08-1529 | 필드별 원천/제약 적절성 | 500자 DOM·저장 | R / PROMPIE-G05 |

<a id="field-prompie-p19-1-f01"></a>

### PROMPIE-P19.1-F01 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

1회당 수업시간 / 선택 / 미확인 / 15,30,45,60,90,120,150,180,240,300분

근거 정확성: 기존 가격행 90분 선택 표시; 미입증: 전체 시간 선택지 S28 L69 시간90분·65,000원 읽기만, P10과 구분.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격행 90분 선택 표시 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 레슨 비용, 입력폼, 1회당 수업시간; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L286-L291); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1530 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G05 |
| G08-1531 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G05 |
| G08-1532 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G05 |
| G08-1533 | 필드별 원천/제약 적절성 | 전체 시간 선택지 | R / PROMPIE-G05 |

<a id="field-prompie-p19-1-f02"></a>

### PROMPIE-P19.1-F02 (field)

**판정:** 직접 근거(일부 속성) · 전체 폼·서버 제약/쓰기 계약 미확정

1회당 레슨비용 / 금액 문자열 / 미확인 / 최대 10자; 쉼표 자동; 수치 한도 미확인

근거 정확성: 70,000원 쉼표 표시, 시간당 환산 이상; 미입증: 최대 10자 DOM 및 실제 저장/서버 계산

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 70,000원 쉼표 표시, 시간당 환산 이상 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 레슨 비용, 입력폼, 1회당 레슨비용; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S12](../SOURCE_INDEX.md#source-s12) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L286-L291); role=supporting_group_record_not_every_property
- [S15](../SOURCE_INDEX.md#source-s15) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json); record_path=플랫폼, 프람피, 관측 사실, 입력 폼(HTML·JS); role=supplementary_platform_observation_group; not every field covered

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

원문 문구 대조: source=S22; pointer=/관측사실/화면/레슨 비용/입력폼/2; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=최대 10자; 쉼표 자동; constraint_local_text=최대 10자; 쉼표 자동; 수치 한도 미확인; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1534 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G05 |
| G08-1535 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G05 |
| G08-1536 | constraint_detail | 최대 10자; 쉼표 자동; 수치 한도 미확인 | R / PROMPIE-G05 |
| G08-1537 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G05 |
| G08-1538 | 필드별 원천/제약 적절성 | 최대 10자 DOM 및 실제 저장/서버 계산 | R / PROMPIE-G05 |

<a id="field-prompie-p20-f01"></a>

### PROMPIE-P20-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

문항별 답변 / 문자열 반복 / 미확인 / 정해진 문항별 15~1,000자; 실제 거부 미시험

근거 정확성: 기존 화면/저장 보고에서 문항별 답변 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, FAQ, 입력폼, 문항별 답변; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index; role=page_context_not_property_proof
- [S28](../SOURCE_INDEX.md#source-s28) · [지정 위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md#L48-L48); role=supporting_group_record_not_every_property

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인

원문 문구 대조: source=S22; pointer=/관측사실/화면/FAQ/입력폼/0; name_type_signature_match=예; requirement_source_text=미확인; requirement_local_text=미확인; requirement_text_difference=아니오; constraint_source_text=정해진 문항별 15~1,000자; constraint_local_text=정해진 문항별 15~1,000자; 실제 거부 미시험; constraint_text_difference=예; semantic_status=기존 문구 보강/축약 대조; 원천·구조화 규칙/전송키 전수 판독 아님

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1539 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1540 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1541 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p21-f01"></a>

### PROMPIE-P21-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

영상 링크 / URL / 미확인 / 전체 입력 폼 미확인

근거 정확성: 기존 화면 보고에서 영상 링크 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 포트폴리오, 입력폼, 영상 링크; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1542 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1543 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1544 | constraint_detail | 전체 입력 폼 미확인 | R / PROMPIE-G02 |
| G08-1545 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1546 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="field-prompie-p22-f01"></a>

### PROMPIE-P22-F01 (field)

**판정:** 간접 근거 · 전체 폼·서버 제약/쓰기 계약 미확정

외부 링크 / URL / 미확인 / 전체 입력 폼 미확인

근거 정확성: 기존 화면 보고에서 외부 링크 정의 연결. R01 원문 배열 이름 일치. 타입·필수·범위·형식·반복·식별자별 원천 직접 입증은 미완.

정의 정합성: R01 이름·타입 및 원문 문구 대조(분석 정의)

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 화면, 링크 및 리뷰, 입력폼, 외부 링크; role=integrated_definition_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions); role=page_context_not_property_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index; role=page_context_not_property_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1547 | server_enforcement | 이번 작업은 기존 자료 재구성이며 실제 허용/거부 시험 없음; 화면/정적/메타/저장 보고의 범위만 적용. | D / PROMPIE-G02 |
| G08-1548 | required_rule | 미확인; 실제 서버 필수 여부 확정 불가 | R / PROMPIE-G02 |
| G08-1549 | constraint_detail | 전체 입력 폼 미확인 | R / PROMPIE-G02 |
| G08-1550 | wire_mapping | 기존 자료의 정확한 쓰기 계약 미확인. 미확인 | D / PROMPIE-G02 |
| G08-1551 | 필드별 원천/제약 적절성 | 해당 필드의 구체 조건·DOM/JS/응답·서버 강제를 동일 사례 원본에 직접 대조할 자료 또는 이번 재판독 범위 부족; 통합 정의는 분석 출처. | R / PROMPIE-G02 |

<a id="cross-field-prompie-p15-1-cross-rule-1"></a>

### PROMPIE-P15.1#cross_rule:1 (cross_field)

**판정:** 일부 확인 · 대표 분기·전체 제약 미확정

상위 카테고리 선택→하위 목록 조회/체크; 신규 연결 저장 미확인

근거 정확성: 기존 복합 관측: 상위 카테고리 선택→하위 목록 조회/체크; 신규 연결 저장 미확인; 관련 페이지 자료·보고의 범위이며 조건별 원천 전수 미판독.

정의 정합성: 복합 주장/페이지 연결 확인; 조합 전수 또는 서버 강제 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1552 | 조건 조합 및 실제 효과 | 동일 계정/대상에서 조건 전후·전체 분기 및 실제 저장/서버 집행 미확인; 단일 상태·분석 기록만으로 일반화하지 않음. | R / PROMPIE-G03 |

<a id="cross-field-prompie-p17-cross-rule-2"></a>

### PROMPIE-P17#cross_rule:2 (cross_field)

**판정:** 일부 확인 · 대표 분기·전체 제약 미확정

단계별 제목/설명 3쌍 관측; 반복/전체 폼 미확인

근거 정확성: 기존 복합 관측: 단계별 제목/설명 3쌍 관측; 반복/전체 폼 미확인; 관련 페이지 자료·보고의 범위이며 조건별 원천 전수 미판독.

정의 정합성: 복합 주장/페이지 연결 확인; 조합 전수 또는 서버 강제 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1553 | 조건 조합 및 실제 효과 | 동일 계정/대상에서 조건 전후·전체 분기 및 실제 저장/서버 집행 미확인; 단일 상태·분석 기록만으로 일반화하지 않음. | R / PROMPIE-G04 |

<a id="cross-field-prompie-p19-1-cross-rule-3"></a>

### PROMPIE-P19.1#cross_rule:3 (cross_field)

**판정:** 직접 근거(일부 속성) · 대표 분기·전체 제약 미확정

커리큘럼별 시간/가격 복수 행; 환산 표시 이상 및 추가/제거 서버 규칙 미확인

근거 정확성: 가격행, 추가·제거 제어 및 환산 이상; 실제 서버 규칙 미확인

정의 정합성: 복합 주장/페이지 연결 확인; 조합 전수 또는 서버 강제 아님

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 가격행, 추가·제거 제어 및 환산 이상; 실제 서버 규칙 미확인 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index)
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions)
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1554 | 조건 조합 및 실제 효과 | 동일 계정/대상에서 조건 전후·전체 분기 및 실제 저장/서버 집행 미확인; 단일 상태·분석 기록만으로 일반화하지 않음. | R / PROMPIE-G05 |

<a id="transition-prompie-t001"></a>

### PROMPIE-T001 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P01 → PROMPIE-P01.1 / 전문가 메뉴 열기 / report / 사이드 메뉴 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L148); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L377); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=256; page_id=PROMPIE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=290; page_id=PROMPIE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L149); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L378); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=257; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=291; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01; lines=1637, 1659; scope=대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 대표 홈 출발 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01.1; lines=1660, 1682; scope=내 프로필 수정 → 전문가 관리 진입 영상 색인; case=사례: P5 / T · 업무: P · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 내 프로필 수정 진입 색인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1555 | 신규/미준비 권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G01 |
| G08-1556 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G01 |

<a id="action-prompie-a001"></a>

### PROMPIE-A001 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

전문가 메뉴 열기 / R05 기존 전문가 로그인 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L148); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L377); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=256; page_id=PROMPIE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=290; page_id=PROMPIE-P01; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L149); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L378); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=257; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=291; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01; lines=1637, 1659; scope=대표 홈페이지부터 전문가 메뉴까지 전체 이동 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 대표 홈 출발 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1557 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G01 |
| G08-1558 | 신규/미준비 권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G01 |

<a id="transition-prompie-t002"></a>

### PROMPIE-T002 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P01.1 → PROMPIE-P04 / 내 프로필 관리 선택 / report / 전문가 프로필

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 내 프로필 수정 → 전문가 관리 진입 영상 색인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L149); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L378); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=257; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=291; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01.1; lines=1660, 1682; scope=내 프로필 수정 → 전문가 관리 진입 영상 색인; case=사례: P5 / T · 업무: P · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 내 프로필 수정 진입 색인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1559 | 정확 경로 연속성 및 최초 등록 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G01 |
| G08-1560 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G01 |

<a id="action-prompie-a002"></a>

### PROMPIE-A002 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

내 프로필 관리 선택 / R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 내 프로필 수정 → 전문가 관리 진입 영상 색인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L149); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L378); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P01.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=257; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=291; page_id=PROMPIE-P01.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01.1; lines=1660, 1682; scope=내 프로필 수정 → 전문가 관리 진입 영상 색인; case=사례: P5 / T · 업무: P · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 내 프로필 수정 진입 색인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1561 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G01 |
| G08-1562 | 정확 경로 연속성 및 최초 등록 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G01 |

<a id="transition-prompie-t003"></a>

### PROMPIE-T003 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P02 → None / 로그인·작업 복귀 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 비로그인/만료 후 로그인 복귀 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L150); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L379); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P02; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=258; page_id=PROMPIE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=292; page_id=PROMPIE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P02; lines=1683, 1705; scope=비로그인/만료 후 로그인 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1563 | 인증 단계 및 복귀 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G01 |
| G08-1564 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G01 |

<a id="action-prompie-a003"></a>

### PROMPIE-A003 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

로그인·작업 복귀 / 비로그인/만료 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 비로그인/만료 후 로그인 복귀 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L150); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L379); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P02; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=258; page_id=PROMPIE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=292; page_id=PROMPIE-P02; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P02; lines=1683, 1705; scope=비로그인/만료 후 로그인 복귀 미확인; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — 로그인 및 복귀 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1565 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G01 |
| G08-1566 | 인증 단계 및 복귀 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G01 |

<a id="transition-prompie-t004"></a>

### PROMPIE-T004 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P03 → None / 전문가 등록/인증 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 최초 전문가 등록·인증 전후 CRUD 진입 미관측

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L151); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L380); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=259; page_id=PROMPIE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=293; page_id=PROMPIE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P03; lines=1706, 1728; scope=최초 전문가 등록·인증 전후 CRUD 진입 미관측; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 최초 전문가 준비→관리 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1567 | 신규 준비·권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G01 |
| G08-1568 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G01 |

<a id="action-prompie-a004"></a>

### PROMPIE-A004 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

전문가 등록/인증 / 최초 전문가 준비 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 최초 전문가 등록·인증 전후 CRUD 진입 미관측 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L151); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L380); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P03; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=259; page_id=PROMPIE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=293; page_id=PROMPIE-P03; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P03; lines=1706, 1728; scope=최초 전문가 등록·인증 전후 CRUD 진입 미관측; case=사례: U / U · 업무: P · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [F][src-009] / [R01P][src-117]; 이전 참조: [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 최초 전문가 준비→관리 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1569 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G01 |
| G08-1570 | 신규 준비·권한 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G01 |

<a id="transition-prompie-t005"></a>

### PROMPIE-T005 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P05 / 기본 정보 선택 / report / 수정 링크/기존값 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1571 | 개별 하위 폼 전수 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1572 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a005"></a>

### PROMPIE-A005 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

기본 정보 선택 / 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1573 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1574 | 개별 하위 폼 전수 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t006"></a>

### PROMPIE-T006 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P06 / 제목 수정 선택 / report / 제목 폼

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L154); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L383); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=262; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=296; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1575 | 다른 계정 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1576 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a006"></a>

### PROMPIE-A006 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

제목 수정 선택 / P10/P11 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L154); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L383); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=262; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=296; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1577 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1578 | 다른 계정 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t007"></a>

### PROMPIE-T007 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P06 → PROMPIE-P05 / 제목 입력·확인 / report / 저장 후 기본 정보 표시 보고

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기본 정보 → 제목 수정 → 확인/저장 화면 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L154); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L383); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=262; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=296; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1579 | 요청 원문/실패 분기 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1580 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a007"></a>

### PROMPIE-A007 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

제목 입력·확인 / P11 같은 값; P10 변경 별도 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기본 정보 → 제목 수정 → 확인/저장 화면 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L154); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L383); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P06; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=262; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=296; page_id=PROMPIE-P06; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1581 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1582 | 요청 원문/실패 분기 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t008"></a>

### PROMPIE-T008 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P07 / 활동명 수정 선택 / candidate / 하위 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L155); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L384); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=263; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=297; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1583 | 실제 열기·저장 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1584 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a008"></a>

### PROMPIE-A008 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

활동명 수정 선택 / 기본 정보 활동명 수정 링크 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L155); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L384); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=263; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=297; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1585 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1586 | 실제 열기·저장 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t009"></a>

### PROMPIE-T009 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P07 → None / 활동명 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L155); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L384); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=263; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=297; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1587 | 전체 폼·결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1588 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a009"></a>

### PROMPIE-A009 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

활동명 입력·저장 / 하위 폼 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L155); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L384); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P07; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=263; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=297; page_id=PROMPIE-P07; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1589 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1590 | 전체 폼·결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t010"></a>

### PROMPIE-T010 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P08 / 주소 수정 선택 / candidate / 하위 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L156); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L385); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=264; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=298; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1591 | 실제 열기·저장 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1592 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a010"></a>

### PROMPIE-A010 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

주소 수정 선택 / 주소 수정 링크 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L156); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L385); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=264; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=298; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1593 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1594 | 실제 열기·저장 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t011"></a>

### PROMPIE-T011 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P08 → None / 주소 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기본 정보의 주소 수정 링크; 개별 폼 진입 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L156); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L385); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=264; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=298; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1595 | 전체 폼·결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1596 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a011"></a>

### PROMPIE-A011 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

주소 입력·저장 / 하위 폼 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기본 정보의 주소 수정 링크; 개별 폼 진입 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L156); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L385); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P08; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=264; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=298; page_id=PROMPIE-P08; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1597 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1598 | 전체 폼·결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t012"></a>

### PROMPIE-T012 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P09 / 가격 정보 수정 선택 / candidate / 하위 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L157); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L386); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=265; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=299; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1599 | 레슨비용과 별개; 실제 열기 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1600 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a012"></a>

### PROMPIE-A012 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

가격 정보 수정 선택 / 제안 가격 공개 설정 링크 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L157); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L386); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=265; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=299; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1601 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1602 | 레슨비용과 별개; 실제 열기 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t013"></a>

### PROMPIE-T013 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P09 → None / 가격 공개 설정 변경·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 가격 공개 관련 기본정보 항목; 실제 폼 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L157); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L386); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=265; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=299; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1603 | 선택지 및 반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1604 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a013"></a>

### PROMPIE-A013 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

가격 공개 설정 변경·저장 / 하위 폼 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 가격 공개 관련 기본정보 항목; 실제 폼 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L157); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L386); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P09; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=265; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=299; page_id=PROMPIE-P09; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1605 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1606 | 선택지 및 반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t014"></a>

### PROMPIE-T014 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P10 / 연령대 수정 선택 / candidate / 하위 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L158); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L387); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=266; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=300; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1607 | 실제 진입 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1608 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a014"></a>

### PROMPIE-A014 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

연령대 수정 선택 / 연령대 표시 링크 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L158); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L387); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=266; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=300; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1609 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1610 | 실제 진입 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t015"></a>

### PROMPIE-T015 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P10 → None / 연령대 공개 설정·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 연령대 표시 설정 관련 항목; 실제 폼 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L158); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L387); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=266; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=300; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1611 | 선택지 및 반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1612 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a015"></a>

### PROMPIE-A015 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

연령대 공개 설정·저장 / 하위 폼 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 연령대 표시 설정 관련 항목; 실제 폼 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L158); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L387); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P10; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=266; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=300; page_id=PROMPIE-P10; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1613 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1614 | 선택지 및 반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t016"></a>

### PROMPIE-T016 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P05 → PROMPIE-P11 / 사진 수정 선택 / candidate / 하위 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L159); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L388); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=267; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=301; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1615 | 실제 진입 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1616 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a016"></a>

### PROMPIE-A016 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

사진 수정 선택 / 프로필 사진 수정 링크 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 제목·활동명·주소 등 수정 진입점 조회 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L153); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L382); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P05; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=261; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=295; page_id=PROMPIE-P05; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L159); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L388); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=267; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=301; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1617 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1618 | 실제 진입 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t017"></a>

### PROMPIE-T017 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P11 → None / 사진 선택·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 사진 수정 진입점 기록; 실제 폼 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L159); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L388); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=267; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=301; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1619 | 파일 규격/반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1620 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a017"></a>

### PROMPIE-A017 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

사진 선택·저장 / 하위 폼 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 사진 수정 진입점 기록; 실제 폼 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L159); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L388); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P11; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=267; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=301; page_id=PROMPIE-P11; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1621 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1622 | 파일 규격/반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t018"></a>

### PROMPIE-T018 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P12 / 위치 및 이동 선택 / report / 체크박스·위치 영역

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L160); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L389); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=268; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=302; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1623 | 실제 저장 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1624 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a018"></a>

### PROMPIE-A018 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

위치 및 이동 선택 / R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L160); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L389); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=268; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=302; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1625 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1626 | 실제 저장 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t019"></a>

### PROMPIE-T019 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P12 → None / 이동·방문·온라인 및 거리 입력·저장 / gap / 저장 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 의뢰인 위치/전문가 위치/온라인 선택 영역 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L160); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L389); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=268; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=302; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1627 | 조합·실제 POST 및 재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1628 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a019"></a>

### PROMPIE-A019 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

이동·방문·온라인 및 거리 입력·저장 / R05 GET/DOM 보고 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 의뢰인 위치/전문가 위치/온라인 선택 영역 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L160); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L389); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P12; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=268; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=302; page_id=PROMPIE-P12; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1629 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1630 | 조합·실제 POST 및 재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t020"></a>

### PROMPIE-T020 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P13 / 전문가 소개 선택 / report / 소개 textarea

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L161); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L390); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=269; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=303; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1631 | 신규 필수 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1632 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a020"></a>

### PROMPIE-A020 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

전문가 소개 선택 / R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L161); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L390); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=269; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=303; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1633 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1634 | 신규 필수 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t021"></a>

### PROMPIE-T021 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P13 → None / 소개 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 소개 편집 화면 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L161); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L390); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=269; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=303; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1635 | 실제 저장 및 서버 제약 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1636 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a021"></a>

### PROMPIE-A021 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

소개 입력·저장 / 소개 GET 및 required 보고 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 소개 편집 화면 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L161); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L390); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P13; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=269; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=303; page_id=PROMPIE-P13; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1637 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1638 | 실제 저장 및 서버 제약 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t022"></a>

### PROMPIE-T022 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P14 / 이력 선택 / report / 학력·교육·경력 목록

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1639 | 각 유형 전체 폼 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1640 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a022"></a>

### PROMPIE-A022 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

이력 선택 / R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1641 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1642 | 각 유형 전체 폼 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t023"></a>

### PROMPIE-T023 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P14 → PROMPIE-P14.1 / 경력·레슨지도 경험 추가 / report / 이력 양식

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 학력·이력 목록 조회와 추가 진입 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L163); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L392); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=271; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=305; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1643 | 학력/교육 별도 입력 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1644 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a023"></a>

### PROMPIE-A023 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

경력·레슨지도 경험 추가 / R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 학력·이력 목록 조회와 추가 진입 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L163); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L392); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=271; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=305; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1645 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1646 | 학력/교육 별도 입력 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t024"></a>

### PROMPIE-T024 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P14.1 → None / 내용·기간·종료일 없음·설명 입력 및 저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 경력 및 레슨지도 이력 추가 폼 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L163); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L392); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=271; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=305; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1647 | 저장 및 종료일 조건 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1648 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a024"></a>

### PROMPIE-A024 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

내용·기간·종료일 없음·설명 입력 및 저장 / 추가 양식까지 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 경력 및 레슨지도 이력 추가 폼 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L163); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L392); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=271; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=305; page_id=PROMPIE-P14.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1649 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1650 | 저장 및 종료일 조건 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t025"></a>

### PROMPIE-T025 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P15 / 제공 레슨 분야 열기 / report / 기존 체크·상위 카테고리

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L164); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L393); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=272; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=306; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1651 | 신규 연결 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G03 |
| G08-1652 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G03 |

<a id="action-prompie-a025"></a>

### PROMPIE-A025 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

제공 레슨 분야 열기 / P5/R05 기존 제공 분야 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L164); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L393); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=272; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=306; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1653 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G03 |
| G08-1654 | 신규 연결 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G03 |

<a id="transition-prompie-t026"></a>

### PROMPIE-T026 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P15 → PROMPIE-P15.1 / 상위 카테고리 선택 / report / 음악 하위 36개 응답·체크 목록 보고(GET)

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 전문가 관리 → 제공 레슨 분야 → 음악 분류 선택

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L164); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L393); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=272; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=306; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=273; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=307; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1655 | 전체 선택지 원문 미보존 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G03 |
| G08-1656 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G03 |

<a id="action-prompie-a026"></a>

### PROMPIE-A026 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

상위 카테고리 선택 / R05 음악 선택 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 전문가 관리 → 제공 레슨 분야 → 음악 분류 선택 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L164); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L393); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=272; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=306; page_id=PROMPIE-P15; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=273; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=307; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1657 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G03 |
| G08-1658 | 전체 선택지 원문 미보존 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G03 |

<a id="transition-prompie-t027"></a>

### PROMPIE-T027 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P15.1 → None / 신규 분야 선택/기존 해제 후 저장 / gap / 연결 추가·제거 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 음악 하위 목록에 보컬·랩 레슨 기존 체크 표시

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=273; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=307; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1659 | 실제 저장 제어/재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G03 |
| G08-1660 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G03 |

<a id="action-prompie-a027"></a>

### PROMPIE-A027 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

신규 분야 선택/기존 해제 후 저장 / 기존 보컬 체크 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 음악 하위 목록에 보컬·랩 레슨 기존 체크 표시 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L165); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L394); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P15.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=273; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=307; page_id=PROMPIE-P15.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1661 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G03 |
| G08-1662 | 실제 저장 제어/재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G03 |

<a id="transition-prompie-t028"></a>

### PROMPIE-T028 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P16 / 레슨 소개 선택 / report / 레슨 소개 및 기존 커리큘럼 링크

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1663 | 개별 폼 결과 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G04 |
| G08-1664 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G04 |

<a id="action-prompie-a028"></a>

### PROMPIE-A028 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

레슨 소개 선택 / 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1665 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G04 |
| G08-1666 | 개별 폼 결과 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G04 |

<a id="transition-prompie-t029"></a>

### PROMPIE-T029 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P16 → None / 레슨 소개 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 레슨 소개 → 기존 커리큘럼 수정 진입 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1667 | 실제 저장/재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |
| G08-1668 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |

<a id="action-prompie-a029"></a>

### PROMPIE-A029 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

레슨 소개 입력·저장 / 레슨 소개 HTML required 보고 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 레슨 소개 → 기존 커리큘럼 수정 진입 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1669 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |
| G08-1670 | 실제 저장/재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |

<a id="transition-prompie-t030"></a>

### PROMPIE-T030 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P16 → PROMPIE-P17 / 커리큘럼 수정 선택 / report / 기존 폼 표시(17 물리칸 보고)

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 레슨 소개 → 기존 커리큘럼 수정 진입 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=275; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=309; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1671 | 정확 상대/전체 URL 및 입력 전수 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G04 |
| G08-1672 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G04 |

<a id="action-prompie-a030"></a>

### PROMPIE-A030 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

커리큘럼 수정 선택 / P11 기존 커리큘럼 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 레슨 소개 → 기존 커리큘럼 수정 진입 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L166); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L395); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P16; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=274; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=308; page_id=PROMPIE-P16; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=275; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=309; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1673 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G04 |
| G08-1674 | 정확 상대/전체 URL 및 입력 전수 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G04 |

<a id="transition-prompie-t031"></a>

### PROMPIE-T031 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P17 → None / 커리큘럼 값 변경·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기존 커리큘럼 수정 폼·가격 행 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=275; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=309; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1675 | 저장 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |
| G08-1676 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |

<a id="action-prompie-a031"></a>

### PROMPIE-A031 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

커리큘럼 값 변경·저장 / 기존 수정 화면 읽기만 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 기존 커리큘럼 수정 폼·가격 행 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L167); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L396); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P17; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=275; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=309; page_id=PROMPIE-P17; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1677 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |
| G08-1678 | 저장 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |

<a id="transition-prompie-t032"></a>

### PROMPIE-T032 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19 → PROMPIE-P18 / 새 커리큘럼 추가 / candidate / 신규 폼 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L168); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L397); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P18; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=276; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=310; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1679 | 실제 열기·생성 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |
| G08-1680 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |

<a id="action-prompie-a032"></a>

### PROMPIE-A032 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

새 커리큘럼 추가 / 기존 가격 화면 새 커리큘럼 버튼 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L168); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L397); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P18; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=276; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=310; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1681 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |
| G08-1682 | 실제 열기·생성 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |

<a id="transition-prompie-t033"></a>

### PROMPIE-T033 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P18 → None / 신규 커리큘럼 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L168); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L397); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P18; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=276; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=310; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1683 | 기존 수정폼과 동일하다고 가정 금지 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |
| G08-1684 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |

<a id="action-prompie-a033"></a>

### PROMPIE-A033 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

신규 커리큘럼 입력·저장 / 신규 폼 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L168); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L397); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P18; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=276; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=310; page_id=PROMPIE-P18; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1685 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G04 |
| G08-1686 | 기존 수정폼과 동일하다고 가정 금지 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G04 |

<a id="transition-prompie-t034"></a>

### PROMPIE-T034 (transition)

**판정:** 직접 근거(일부 속성) · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P19 / 레슨 비용 선택 / report / 기존 커리큘럼별 가격 행

근거 정확성: 기존 가격 행 표시; 진입 동작·동일 ID는 보고; 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격 행 표시; 진입 동작·동일 ID는 보고 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1687 | 신규 추가/삭제 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |
| G08-1688 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |

<a id="action-prompie-a034"></a>

### PROMPIE-A034 (action)

**판정:** 직접 근거(일부 속성) · 실제 행위/후속 효과 미충족

레슨 비용 선택 / P10/P11 기존 랩/R05 별도 GET / report

근거 정확성: 기존 가격 행 표시; 진입 동작·동일 ID는 보고; 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격 행 표시; 진입 동작·동일 ID는 보고 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1689 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |
| G08-1690 | 신규 추가/삭제 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |

<a id="transition-prompie-t035"></a>

### PROMPIE-T035 (transition)

**판정:** 이전 직접 기록(재판독 제한) · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19 → PROMPIE-P19.1 / 수정 상태 진입 / screen / 시간·비용 입력 행 표시

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1691 | 다중 행 저장 규칙 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |
| G08-1692 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |

<a id="action-prompie-a035"></a>

### PROMPIE-A035 (action)

**판정:** 이전 직접 기록(재판독 제한) · 실제 행위/후속 효과 미충족

수정 상태 진입 / P10 기존 가격 행 / screen

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1693 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |
| G08-1694 | 다중 행 저장 규칙 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |

<a id="transition-prompie-t036"></a>

### PROMPIE-T036 (transition)

**판정:** 이전 직접 기록(재판독 제한) · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.1 → PROMPIE-P19.1 / 시간·금액 입력 / screen / 70,000원 및 환산 표시 이상 사례

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1695 | 실제 서버 환산 규칙 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |
| G08-1696 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |

<a id="action-prompie-a036"></a>

### PROMPIE-A036 (action)

**판정:** 이전 직접 기록(재판독 제한) · 실제 행위/후속 효과 미충족

시간·금액 입력 / P10 90분 기존 행 / screen

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1697 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |
| G08-1698 | 실제 서버 환산 규칙 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |

<a id="transition-prompie-t037"></a>

### PROMPIE-T037 (transition)

**판정:** 이전 직접 기록(재판독 제한) · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.1 → PROMPIE-P19.2 / 저장 / screen / 저장 완료 안내·90분 70,000원 표시

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L171); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L400); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.2; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=279; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=313; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1699 | 요청 경로/본문·정확 팝업 형태 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |
| G08-1700 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |

<a id="action-prompie-a037"></a>

### PROMPIE-A037 (action)

**판정:** 이전 직접 기록(재판독 제한) · 실제 행위/후속 효과 미충족

저장 / P10 가격 저장 / screen

근거 정확성: 기존 screen 판정은 화면/상태 근거로 제한; 클릭 인과·연속성 별도. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L171); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L400); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.2; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=279; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=313; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1701 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |
| G08-1702 | 요청 경로/본문·정확 팝업 형태 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |

<a id="transition-prompie-t038"></a>

### PROMPIE-T038 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.2 → PROMPIE-P23 / 공개 프로필 확인 / report / 가격 표시 보고, 복구는 별도

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 가격 저장 확인창 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L171); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L400); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.2; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=279; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=313; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L176); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L405); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P23; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=284; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=318; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1703 | 동일 ID 및 원시 저장 검증 미완 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |
| G08-1704 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |

<a id="action-prompie-a038"></a>

### PROMPIE-A038 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

공개 프로필 확인 / P10 저장 후 공개 프로필 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 가격 저장 확인창 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L171); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L400); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.2; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=279; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=313; page_id=PROMPIE-P19.2; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L176); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L405); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P23; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=284; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=318; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1705 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G05 |
| G08-1706 | 동일 ID 및 원시 저장 검증 미완 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G05 |

<a id="transition-prompie-t039"></a>

### PROMPIE-T039 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.1 → None / 가격 행 추가 / candidate / 신규 행 표시/저장 미확인

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1707 | 실제 클릭·반복 규칙 및 결과 부족 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G05 |
| G08-1708 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G05 |

<a id="action-prompie-a039"></a>

### PROMPIE-A039 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

가격 행 추가 / + 가격 행 추가 버튼 표시 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; operation_id=PROMPIE-C; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1709 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G05 |
| G08-1710 | 실제 클릭·반복 규칙 및 결과 부족 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G05 |

<a id="transition-prompie-t040"></a>

### PROMPIE-T040 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.1 → None / 가격 행 제거 / candidate / 삭제 결과 미확인

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1711 | 실제 클릭·재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G05 |
| G08-1712 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G05 |

<a id="action-prompie-a040"></a>

### PROMPIE-A040 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

가격 행 제거 / - 행 제거 버튼 표시 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L170); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L399); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.1; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=278; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=312; page_id=PROMPIE-P19.1; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1713 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G05 |
| G08-1714 | 실제 클릭·재조회 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G05 |

<a id="transition-prompie-t041"></a>

### PROMPIE-T041 (transition)

**판정:** 일부 확인 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19 → PROMPIE-P19.3 / 커리큘럼 삭제 / candidate / 확인 화면 후보

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L172); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L401); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.3; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=280; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=314; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1715 | 실제 클릭·확인창 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G06 |
| G08-1716 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G06 |

<a id="action-prompie-a041"></a>

### PROMPIE-A041 (action)

**판정:** 일부 확인 · 실제 행위/후속 효과 미충족

커리큘럼 삭제 / 커리큘럼 삭제 버튼 표시 / candidate

근거 정확성: 버튼/분기/목적지 후보; 실제 동작·효과 미입증. 출발 페이지 이전 사례 범위: 기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L169); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L398); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=277; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=311; page_id=PROMPIE-P19; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L172); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L401); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.3; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=280; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=314; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1717 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G06 |
| G08-1718 | 실제 클릭·확인창 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G06 |

<a id="transition-prompie-t042"></a>

### PROMPIE-T042 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P19.3 → None / 확인/취소 / gap / 삭제 후 결과 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 삭제 버튼 표시 보고, 실제 확인 화면 미관측

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L172); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L401); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.3; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=280; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=314; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1719 | 동일 커리큘럼 재조회 부재 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G06 |
| G08-1720 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G06 |

<a id="action-prompie-a042"></a>

### PROMPIE-A042 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

확인/취소 / 확인창 미관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 삭제 버튼 표시 보고, 실제 확인 화면 미관측 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L172); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L401); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P19.3; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=280; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=314; page_id=PROMPIE-P19.3; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; operation_id=PROMPIE-D; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1721 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G06 |
| G08-1722 | 동일 커리큘럼 재조회 부재 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G06 |

<a id="transition-prompie-t043"></a>

### PROMPIE-T043 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P20 / FAQ 선택 / report / 고정 질문 목록

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L173); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L402); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=281; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=315; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1723 | 전체 문항·필수 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1724 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a043"></a>

### PROMPIE-A043 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

FAQ 선택 / P11/R05 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L173); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L402); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=281; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=315; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1725 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1726 | 전체 문항·필수 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t044"></a>

### PROMPIE-T044 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P20 → PROMPIE-P20 / 문항 수정·답변 입력 후 저장하기 / report / 문항 아래 표시 및 200 보고

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 FAQ 답변 편집 → 표시 확인 보고

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L173); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L402); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=281; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=315; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1727 | 길이 위반·다른 문항 서버 검증 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1728 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a044"></a>

### PROMPIE-A044 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

문항 수정·답변 입력 후 저장하기 / P11 동일값 답변 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 FAQ 답변 편집 → 표시 확인 보고 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L173); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L402); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P20; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=281; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=315; page_id=PROMPIE-P20; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1729 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1730 | 길이 위반·다른 문항 서버 검증 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t045"></a>

### PROMPIE-T045 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P21 / 포트폴리오 선택 / report / 관리 경로 기록

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L174); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L403); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=282; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=316; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1731 | 별도 편집 전체 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1732 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a045"></a>

### PROMPIE-A045 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

포트폴리오 선택 / R05 섹션 GET/기존 표시 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L174); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L403); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=282; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=316; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1733 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1734 | 별도 편집 전체 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t046"></a>

### PROMPIE-T046 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P21 → None / 영상 링크 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L174); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L403); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=282; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=316; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1735 | 전체 폼/반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1736 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a046"></a>

### PROMPIE-A046 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

영상 링크 입력·저장 / 폼 상세 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L174); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L403); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P21; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=282; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=316; page_id=PROMPIE-P21; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1737 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1738 | 전체 폼/반영 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t047"></a>

### PROMPIE-T047 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P22 / 링크 및 리뷰 선택 / report / 관리 경로 기록

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L175); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L404); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=283; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=317; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1739 | 별도 업무 범위 미정 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |
| G08-1740 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |

<a id="action-prompie-a047"></a>

### PROMPIE-A047 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

링크 및 리뷰 선택 / R05 섹션 GET / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L175); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L404); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=283; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=317; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1741 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G02 |
| G08-1742 | 별도 업무 범위 미정 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G02 |

<a id="transition-prompie-t048"></a>

### PROMPIE-T048 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P22 → None / 외부 링크 편집·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 관리 탭·경로 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L175); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L404); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=283; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=317; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1743 | 리뷰 요청과 링크 저장 구분 필요 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1744 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a048"></a>

### PROMPIE-A048 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

외부 링크 편집·저장 / 링크/리뷰 저장 미확인 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 관리 탭·경로 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L175); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L404); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P22; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=283; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=317; page_id=PROMPIE-P22; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1745 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1746 | 리뷰 요청과 링크 저장 구분 필요 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="transition-prompie-t049"></a>

### PROMPIE-T049 (transition)

**판정:** 간접 근거 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P04 → PROMPIE-P23 / 공개 프로필 보기 / report / 제목·FAQ·수강료 표시

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L176); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L405); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P23; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=284; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=318; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1747 | 비로그인 공개/대상별 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G07 |
| G08-1748 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G07 |

<a id="action-prompie-a049"></a>

### PROMPIE-A049 (action)

**판정:** 간접 근거 · 실제 행위/후속 효과 미충족

공개 프로필 보기 / P10/P11 기존 전문가 / report

근거 정확성: 기존 행동/결과 보고에 의존; 출발·도착 화면 동시 존재만으로 인과 입증 불가. 출발 페이지 이전 사례 범위: 기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L152); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L381); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P04; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=260; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=294; page_id=PROMPIE-P04; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L176); scope=STEP05 page row (condition, evidence index); role=destination_page_context_not_causal_proof
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L405); scope=R01 location and case record; role=destination_page_context_not_causal_proof
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P23; scope=R05 latest page row (URL and observation conditions); role=destination_page_context_not_causal_proof
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23); scope=STEP05 evidence index; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=284; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [링크](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=318; page_id=PROMPIE-P23; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=destination_page_context_not_causal_proof
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; operation_id=PROMPIE-R; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1749 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | R / PROMPIE-G07 |
| G08-1750 | 비로그인 공개/대상별 조건 미확인 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | R / PROMPIE-G07 |

<a id="transition-prompie-t050"></a>

### PROMPIE-T050 (transition)

**판정:** 미확보 · 동일 사례 연속성·조건 일반화 미충족

PROMPIE-P14 → None / 학력·교육 이수 입력·저장 / gap / 미확인

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 학력·이력 목록 조회와 추가 진입 기록

정의 정합성: A↔T·출발/도착·조건 일치 및 URL 일치(정의 내부); 실제 클릭 인과 별도

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1751 | 개별 양식 전체 및 저장 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |
| G08-1752 | 전이 인과·조건·동일 대상 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |

<a id="action-prompie-a050"></a>

### PROMPIE-A050 (action)

**판정:** 미확보 · 실제 행위/후속 효과 미충족

학력·교육 이수 입력·저장 / 학력·교육 이수 목록/추가 진입만 관측 / gap

근거 정확성: 해당 행동/전이 관측 미확보. 관련 페이지는 경로 근거 아님. 출발 페이지 이전 사례 범위: 학력·이력 목록 조회와 추가 진입 기록 연결된 필드는 사용 후보이며 실제 입력·전송을 증명하지 않음.

정의 정합성: A↔T·페이지·조건·필드 참조 내부 일치; 버튼 표시와 실행 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · role=action→transition
- [S08](../SOURCE_INDEX.md#source-s08) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md#L162); scope=STEP05 page row (condition, evidence index); role=source_page_context_and_record
- [S03](../SOURCE_INDEX.md#source-s03) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/R01-PAGE-TRANSITION-CHECKLIST-REVIEW-20261214.md#L391); scope=R01 location and case record; role=source_page_context_and_record
- [S14](../SOURCE_INDEX.md#source-s14) · [지정 위치](https://github.com/ik-e/chaja-you/blob/4eccd9d68595a97d89df8eb8c7226eca5539ec24/docs/artifacts/research/R05-PAGE-TRANSITION-CHECKLIST-20261214.json); record_id=PROMPIE-P14; scope=R05 latest page row (URL and observation conditions); role=source_page_context_and_record
- [S09](../SOURCE_INDEX.md#source-s09) · [지정 위치](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14); scope=STEP05 evidence index; role=source_page_context_and_record
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=270; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record; 이전 참조: [링크](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [링크](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203)
- [LOCAL-STEP03-CHECKLIST](../SOURCE_INDEX.md#source-local-step03-checklist) · 2026-12-14_STEP03_R03_page_transition_working_checklist(1).md; line=304; page_id=PROMPIE-P14; scope=기존 R03 전이/조건 행, 원본 재판독 아님; role=source_page_context_and_record
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; operation_id=PROMPIE-U; role=operation_context_prior_report_not_independent_edge_proof

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1753 | 동작 제어/실행 조건 | 동일 세션·대상에서 출발 동작과 도착 화면/상태의 연속 원천 및 조건별 재현성 부족. | N / PROMPIE-G02 |
| G08-1754 | 개별 양식 전체 및 저장 결과 미관측 | 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | N / PROMPIE-G02 |

<a id="result-prompie-c-res01"></a>

### PROMPIE-C-RES01 (result)

**판정:** 일부 확인 · 동일 대상·실제 효과·지속성 전체 미충족

신규 제공 분야 연결 / 부분 근거 / 음악 하위 36개 GET 200 보고 및 기존 보컬 선택 확인; 신규 연결 없음.

근거 정확성: 음악 하위 36개 GET 200 보고 및 기존 보컬 선택 확인; 신규 연결 없음. / 하위 목록 응답·기존 체크를 신규 등록으로 간주 금지. / P04 기존 값으로 새 ID 생성 증거 아님

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 등록; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-C; transition_refs=PROMPIE-T025, PROMPIE-T026, PROMPIE-T027; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L80-L86); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201-L205); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1755 | 쓰기·신규 연결 재조회 및 선택 제한 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G03 |
| G08-1756 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. P04 기존 값으로 새 ID 생성 증거 아님; NW-PP-02 음악 분류 GET 200/36개 요약; POST 저장/새 ID 원문 없음 | R / PROMPIE-G03 |

<a id="result-prompie-c-res02"></a>

### PROMPIE-C-RES02 (result)

**판정:** 일부 확인 · 동일 대상·실제 효과·지속성 전체 미충족

신규 커리큘럼 생성 / 버튼·구조만 / 신규 추가 버튼 및 기존 수정 폼만 관측.

근거 정확성: 신규 추가 버튼 및 기존 수정 폼만 관측. / 기존 커리큘럼 편집 진입은 신규 생성 아님. / P04 기존 값으로 새 ID 생성 증거 아님

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 등록; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-C; transition_refs=PROMPIE-T032, PROMPIE-T033, PROMPIE-T028, PROMPIE-T034; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L80-L86); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201-L205); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1757 | 신규 생성 화면·ID·저장 결과 미관측. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | N / PROMPIE-G04 |
| G08-1758 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. P04 기존 값으로 새 ID 생성 증거 아님; NW-PP-02 음악 분류 GET 200/36개 요약; POST 저장/새 ID 원문 없음 | R / PROMPIE-G04 |

<a id="result-prompie-c-res03"></a>

### PROMPIE-C-RES03 (result)

**판정:** 직접 근거(일부 속성) · 동일 대상·실제 효과·지속성 전체 미충족

기존 커리큘럼에 신규 가격 행 추가 / 버튼·구조만 / 시간별 가격 행 추가 제어와 기존 행만 확인.

근거 정확성: 기존 가격행 및 추가 제어만, 신규 생성 아님; 시간별 가격 행 추가 제어와 기존 행만 확인. / 기존 가격 변경이나 + 버튼만으로 신규 가격 행 생성 성공 불가. / P04 기존 값으로 새 ID 생성 증거 아님

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격행 및 추가 제어만, 신규 생성 아님 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 등록; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-C; transition_refs=PROMPIE-T034, PROMPIE-T035, PROMPIE-T039; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L80-L86); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201-L205); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1759 | 행 추가 실행·저장·행 식별 규칙 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G05 |
| G08-1760 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. P04 기존 값으로 새 ID 생성 증거 아님; NW-PP-02 음악 분류 GET 200/36개 요약; POST 저장/새 ID 원문 없음 | R / PROMPIE-G05 |

<a id="result-prompie-r-res01"></a>

### PROMPIE-R-RES01 (result)

**판정:** 직접 근거(일부 속성) · 동일 대상·실제 효과·지속성 전체 미충족

전문가 관리·기존 커리큘럼 조회 / 한정 결과 기록 / P01 가격행, P04 기존 커리큘럼 폼, NW-PP-01 하위 HTML GET 200 요약.

근거 정확성: 기존 가격 행 90분/70,000원 표시, GET·다른 폼 별도; P01 가격행, P04 기존 커리큘럼 폼, NW-PP-01 하위 HTML GET 200 요약. / 기본 정보의 제안 가격 공개 여부를 실제 레슨 비용으로 해석 금지. / 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격 행 90분/70,000원 표시, GET·다른 폼 별도 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 조회; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-R; transition_refs=PROMPIE-T028, PROMPIE-T030, PROMPIE-T034, PROMPIE-T035; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~00:58, 01:16~01:25 (기존 구간표); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L38-L39); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L82-L86)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1761 | 각 자원 ID·전체 목록 및 원문 미확보. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G07 |
| G08-1762 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인; NW-PP-01 하위 화면 HTML GET 200 요약, NW-PP-02 음악 하위 목록 | R / PROMPIE-G07 |

<a id="result-prompie-r-res02"></a>

### PROMPIE-R-RES02 (result)

**판정:** 간접 근거 · 동일 대상·실제 효과·지속성 전체 미충족

공개 프로필·가격 조회 / 한정 결과 기록 / P02/P03 공개 제목·수강료 및 P11 공개값 보고.

근거 정확성: P02/P03 공개 제목·수강료 및 P11 공개값 보고. / 다른 전문가/커리큘럼 가격과 혼합 금지. / 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 조회; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-R; transition_refs=PROMPIE-T038, PROMPIE-T049; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~00:58, 01:16~01:25 (기존 구간표); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L38-L39); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L82-L86)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1763 | 공개 대상 고정 ID·비로그인·전체 가격행 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G07 |
| G08-1764 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인; NW-PP-01 하위 화면 HTML GET 200 요약, NW-PP-02 음악 하위 목록 | R / PROMPIE-G07 |

<a id="result-prompie-u-res01"></a>

### PROMPIE-U-RES01 (result)

**판정:** 간접 근거 · 동일 대상·실제 효과·지속성 전체 미충족

프로필 제목 수정 / 한정 결과 기록 / P10 제목 변경·복구, P11 동일값 저장 및 공개값 대조 보고.

근거 정확성: P10 제목 변경·복구, P11 동일값 저장 및 공개값 대조 보고. / 같은 값 저장은 새 제목 변경 인과의 증거가 아님. / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 수정; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-U; transition_refs=PROMPIE-T006, PROMPIE-T007, PROMPIE-T049; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1765 | 고정 ID·원시 POST 응답 제한. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G02 |
| G08-1766 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보 | R / PROMPIE-G02 |

<a id="result-prompie-u-res02"></a>

### PROMPIE-U-RES02 (result)

**판정:** 간접 근거 · 동일 대상·실제 효과·지속성 전체 미충족

고정 FAQ 답변 수정 / 한정 결과 기록 / P11 문항별 POST 200 및 동일 67자 답변 표시 보고.

근거 정확성: P11 문항별 POST 200 및 동일 67자 답변 표시 보고. / 질문 ID가 다른 답변 또는 동일값 표시만으로 새 변경 입증 금지. / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 수정; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-U; transition_refs=PROMPIE-T043, PROMPIE-T044, PROMPIE-T049; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1767 | 다른 값 변경 및 모든 문항 원문/길이 집행 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G02 |
| G08-1768 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보 | R / PROMPIE-G02 |

<a id="result-prompie-u-res03"></a>

### PROMPIE-U-RES03 (result)

**판정:** 직접 근거(일부 속성) · 동일 대상·실제 효과·지속성 전체 미충족

기존 커리큘럼 가격 행 수정 / 한정 결과 기록 / P10 저장 안내, 90분 70,000원 표시와 공개 가격·65,000원 복구 보고. 환산 표시 이상 기록.

근거 정확성: 기존 가격 입력 상태 및 환산 표시 이상만, 저장/공개/복구 보고 별도; P10 저장 안내, 90분 70,000원 표시와 공개 가격·65,000원 복구 보고. 환산 표시 이상 기록. / 비정상 환산 UI를 서버 가격 오류로 단정하거나 토스트만으로 완료 처리 금지. / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 기존 가격 입력 상태 및 환산 표시 이상만, 저장/공개/복구 보고 별도 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 수정; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-U; transition_refs=PROMPIE-T035, PROMPIE-T036, PROMPIE-T037, PROMPIE-T038; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1769 | 가격행 ID·비용 저장 요청·서버 환산값 미확보. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G05 |
| G08-1770 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보 | R / PROMPIE-G05 |

<a id="result-prompie-u-res04"></a>

### PROMPIE-U-RES04 (result)

**판정:** 일부 확인 · 동일 대상·실제 효과·지속성 전체 미충족

기존 커리큘럼 본문·기타 구역 수정 / 부분 근거 / 기존 수정 폼/구역 링크·HTML 일부 기록, 실제 해당 저장 결과 미관측.

근거 정확성: 기존 수정 폼/구역 링크·HTML 일부 기록, 실제 해당 저장 결과 미관측. / 제목/FAQ 저장을 전체 커리큘럼 및 기타 구역의 저장으로 일반화 금지. / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 수정; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-U; transition_refs=PROMPIE-T009, PROMPIE-T011, PROMPIE-T013, PROMPIE-T015, PROMPIE-T017, PROMPIE-T019, PROMPIE-T021, PROMPIE-T024, PROMPIE-T031, PROMPIE-T046, PROMPIE-T048; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1771 | 구역별 폼·저장 및 재조회 미확인; 기존 커리큘럼 17칸 보고와 실제 정의 수 차이. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G02 |
| G08-1772 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보 | R / PROMPIE-G02 |

<a id="result-prompie-d-res01"></a>

### PROMPIE-D-RES01 (result)

**판정:** 미확보 · 동일 대상·실제 효과·지속성 전체 미충족

제공 분야 연결 해제 / 미관측 / 기존 체크 목록, 해제 저장 및 결과 미관측.

근거 정확성: 기존 체크 목록, 해제 저장 및 결과 미관측. / 선택 상태 변경 또는 카테고리 전환은 삭제 아님. / 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 삭제; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-D; transition_refs=PROMPIE-T025, PROMPIE-T026, PROMPIE-T027; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L270-L278); [R01 통합 기록](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1773 | 해제 지원과 하위 자원 영향·저장 결과 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | N / PROMPIE-G03 |
| G08-1774 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분; 실제 삭제 요청/응답 없음 | N / PROMPIE-G03 |

<a id="result-prompie-d-res02"></a>

### PROMPIE-D-RES02 (result)

**판정:** 직접 근거(일부 속성) · 동일 대상·실제 효과·지속성 전체 미충족

가격 행 제거 / 버튼·구조만 / 행 제거 제어 표시만 관측.

근거 정확성: 행 제거 제어 표시, 제거 실행 아님; 행 제거 제어 표시만 관측. / 가격 행 제거와 커리큘럼 자체 삭제 구분. / 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 행 제거 제어 표시, 제거 실행 아님 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 삭제; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-D; transition_refs=PROMPIE-T035, PROMPIE-T040; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L270-L278); [R01 통합 기록](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1775 | 행별 ID/저장/삭제 후 결과 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G05 |
| G08-1776 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분; 실제 삭제 요청/응답 없음 | R / PROMPIE-G05 |

<a id="result-prompie-d-res03"></a>

### PROMPIE-D-RES03 (result)

**판정:** 직접 근거(일부 속성) · 동일 대상·실제 효과·지속성 전체 미충족

커리큘럼 자체 삭제 / 버튼·구조만 / 삭제 버튼만 관측; 확인 화면·실행·결과 없음.

근거 정확성: 삭제 제어 표시, 커리큘럼 삭제 성공 아님; 삭제 버튼만 관측; 확인 화면·실행·결과 없음. / 버튼 표시 또는 가격 행 하나의 부재는 커리큘럼 삭제 아님. / 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분

정의 정합성: 업무·결과 페이지·전이 및 성공 제안 참조 확인; 관측/판정 구분

**직접 근거(이전 확인 범위만)**

| 원본 | 사례 | 확인 범위 | 한계 |
| --- | --- | --- | --- |
| [RAW-013](../SOURCE_INDEX.md#source-raw-013) | P10 | 삭제 제어 표시, 커리큘럼 삭제 성공 아님 | 서버 계산 오류 단정 금지; 실제 저장/복구는 보고 별도 |

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [S22](../SOURCE_INDEX.md#source-s22) · [지정 위치](https://github.com/ik-e/chaja-you/blob/5db7bf66221c4faa62a9d035f0ca630f426f9a48/docs/artifacts/research/platform-reference-20261212/prompie.json); record_path=관측사실, 업무, 삭제; role=existing R01 completion condition and observation, not new execution
- [REF-STEP04](../SOURCE_INDEX.md#source-ref-step04) · operation_id=PROMPIE-D; transition_refs=PROMPIE-T041, PROMPIE-T042; role=inherited observation fragments, source and destination context may not prove causal transition
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; role=earlier R03 case and source links, not new raw review; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L270-L278); [R01 통합 기록](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

REF07 발견: V07-09

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1777 | 실제 확인창·대상 ID·삭제 결과 및 관련 가격행 영향 미확인. | 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | R / PROMPIE-G06 |
| G08-1778 | 동일 대상 결과·재조회/응답 | 결과 확인 방법은 제안이며 실제 성공 입증 아님. 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분; 실제 삭제 요청/응답 없음 | R / PROMPIE-G06 |

<a id="workflow-prompie-c"></a>

### PROMPIE-C (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

신규 커리큘럼 또는 제공 레슨 분야 연결 / 신규 추가 버튼과 기존 폼은 관측, 실제 신규 생성 화면/저장/조회 없음

근거 정확성: 신규 추가 버튼과 기존 폼은 관측, 실제 신규 생성 화면/저장/조회 없음 / P04 기존 값으로 새 ID 생성 증거 아님 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L80-L86); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201-L205); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1779 | 기존 공백 | 새 커리큘럼/가격행/분야 연결 각각 생성 조건 및 결과 구분 | R / PROMPIE-G04 |
| G08-1780 | 업무 완료 및 사례 결합 금지 | P04 기존 값으로 새 ID 생성 증거 아님; NW-PP-02 음악 분류 GET 200/36개 요약; POST 저장/새 ID 원문 없음 | R / PROMPIE-G04 |

<a id="crud-result-summary-prompie-c"></a>

### PROMPIE-C (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

신규 커리큘럼 또는 제공 레슨 분야 연결 / 신규 추가 버튼과 기존 폼은 관측, 실제 신규 생성 화면/저장/조회 없음

근거 정확성: 신규 추가 버튼과 기존 폼은 관측, 실제 신규 생성 화면/저장/조회 없음 / P04 기존 값으로 새 ID 생성 증거 아님 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=221; line_end=236; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L80-L86); [R03 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201-L205); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P18; lines=2099, 2121; scope=새 커리큘럼 추가 버튼 관측 보고, 실제 생성 화면 미확인; case=사례: U / U · 업무: C · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1781 | 업무 결과 동일 대상/상위 기준 | P04 기존 값으로 새 ID 생성 증거 아님; NW-PP-02 음악 분류 GET 200/36개 요약; POST 저장/새 ID 원문 없음; 결과 규칙은 제안으로 유지. | R / PROMPIE-G04 |

<a id="workflow-prompie-r"></a>

### PROMPIE-R (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

전문가 프로필/기존 커리큘럼 및 공개 수강료 / P01 가격행, P02/P03 공개 제목·수강료, P04 기존 폼 표시

근거 정확성: P01 가격행, P02/P03 공개 제목·수강료, P04 기존 폼 표시 / 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~00:58, 01:16~01:25 (기존 구간표); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L38-L39); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L82-L86)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P01.1; lines=1660, 1682; scope=내 프로필 수정 → 전문가 관리 진입 영상 색인; case=사례: P5 / T · 업무: P · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 내 프로필 수정 진입 색인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1782 | 기존 공백 | 비로그인 조회, 전체 제공 분야/커리큘럼 목록 및 원문 | R / PROMPIE-G07 |
| G08-1783 | 업무 완료 및 사례 결합 금지 | 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인; NW-PP-01 하위 화면 HTML GET 200 요약, NW-PP-02 음악 하위 목록 | R / PROMPIE-G07 |

<a id="crud-result-summary-prompie-r"></a>

### PROMPIE-R (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

전문가 프로필/기존 커리큘럼 및 공개 수강료 / P01 가격행, P02/P03 공개 제목·수강료, P04 기존 폼 표시

근거 정확성: P01 가격행, P02/P03 공개 제목·수강료, P04 기존 폼 표시 / 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=236; line_end=251; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png) / [P04](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/09_curriculum_edit_read.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:49~00:58, 01:16~01:25 (기존 구간표); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L38-L39); [R05 Network 기록](https://github.com/ik-e/chaja-you/blob/4358bee38080cf6d9afe35f11c8afb5a56c5d14b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.md#L82-L86)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1784 | 업무 결과 동일 대상/상위 기준 | 커리큘럼 제목/분류/사진 일치; 객체 ID 전 구간은 미확인; NW-PP-01 하위 화면 HTML GET 200 요약, NW-PP-02 음악 하위 목록; 결과 규칙은 제안으로 유지. | R / PROMPIE-G07 |

<a id="workflow-prompie-u"></a>

### PROMPIE-U (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 프로필 제목·기존 커리큘럼 수강료 / P01 70,000원 입력, P02 시연 제목·90분 70,000원, P03 원래 제목·90분 65,000원

근거 정확성: P01 70,000원 입력, P02 시연 제목·90분 70,000원, P03 원래 제목·90분 65,000원 / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14; lines=1959, 1981; scope=학력·이력 목록 조회와 추가 진입 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-3][src-129] 00:00~00:09.03 (색인 전체) / [R03 L203][src-130]; 이전 참조: [REF-d85c870f8d0e](../SOURCE_INDEX.md#source-ref-d85c870f8d0e) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-3_%ED%95%99%EB%A0%A5%EA%B3%BC_%EC%9D%B4%EB%A0%A5_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 목록·추가 진입 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1785 | 기존 공백 | 가격 환산 비정상 표시는 UI 현상으로 한정; 신규/다중 가격행·기타 구역 및 저장 오류 | R / PROMPIE-G02 |
| G08-1786 | 업무 완료 및 사례 결합 금지 | 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보 | R / PROMPIE-G02 |

<a id="crud-result-summary-prompie-u"></a>

### PROMPIE-U (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 프로필 제목·기존 커리큘럼 수강료 / P01 70,000원 입력, P02 시연 제목·90분 70,000원, P03 원래 제목·90분 65,000원

근거 정확성: P01 70,000원 입력, P02 시연 제목·90분 70,000원, P03 원래 제목·90분 65,000원 / 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=251; line_end=266; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) / [P02](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/09_result_public_price.png) / [P03](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/11_restore_verified_public.png); [R04 12/10 영상](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4) 00:06~01:25 (기존 구간표); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L46-L53); [R04 프람피 상세](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C.md#L76-L84); [R04 재점검 종합 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%9E%85%EB%A0%A5%EC%A0%88%EC%B0%A8_%EC%9E%AC%EC%A0%90%EA%B2%80_%EC%A2%85%ED%95%A9%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L160-L163)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P06; lines=1775, 1797; scope=기본 정보 → 제목 수정 → 확인/저장 화면 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 제목 변경/확인 보고, P02/P03 공개 값 비교
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P05; lines=1752, 1774; scope=기존 제목·활동명·주소 등 수정 진입점 조회; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R03 L201][src-120] / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L201), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P23; lines=2285, 2307; scope=기존 공개 프로필에 본인인증·안전전문가·안전결제 가능 표시, 랩 레슨·수강료·포트폴리오 탭; case=사례: P11PUB / D · 업무: C/R/U · 조건: 로그인 세션에서 조회(보고); 비로그인 미확인 / 대상: 기존 전문가; 방문자 계정 미확인 / 대상 본인인증·안전전문가·안전결제 가능 표시 / 공개 프로필, 기존 랩 레슨 / 대상 인증 표시 직접 확인; 최초 준비 경로 미확인; prior_locator_text=기존 근거/구간: [PS1][src-143] / [P11V][src-121] 00:49~01:01 / [R01P][src-117]; 이전 참조: [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P20; lines=2216, 2238; scope=기존 FAQ 답변 편집 → 표시 확인 보고; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:07~00:35(제목·FAQ 구간) / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.2; lines=2168, 2192; scope=가격 저장 확인창 기록; case=사례: P10 / T · 업무: U · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:45 / [R03REF][src-033] / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-3c6d632f9bba](../SOURCE_INDEX.md#source-ref-3c6d632f9bba) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P07; lines=1798, 1820; scope=기본 정보에서 활동명 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 활동명 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P08; lines=1821, 1843; scope=기본 정보의 주소 수정 링크; 개별 폼 진입 미확인; case=사례: P5 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [PV1-2-1][src-119] 00:03 / [R01P][src-117]; 이전 참조: [REF-3a9fa1fd6948](../SOURCE_INDEX.md#source-ref-3a9fa1fd6948) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-1_%ED%94%84%EB%A1%9C%ED%95%84_%EA%B8%B0%EB%B3%B8_%EC%A0%95%EB%B3%B4.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 주소 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P09; lines=1844, 1866; scope=가격 공개 관련 기본정보 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P10; lines=1867, 1889; scope=연령대 표시 설정 관련 항목; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 연령대 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P11; lines=1890, 1912; scope=사진 수정 진입점 기록; 실제 폼 미확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): X — 사진 개별 폼·저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P12; lines=1913, 1935; scope=의뢰인 위치/전문가 위치/온라인 선택 영역 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-3][src-122] 00:03 / [R03 L204][src-123] / [R01P][src-117]; 이전 참조: [REF-eb029f1ab802](../SOURCE_INDEX.md#source-ref-eb029f1ab802) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-3_%EC%9C%84%EC%B9%98_%EB%B0%8F_%EC%9D%B4%EB%8F%99_%EC%84%A4%EC%A0%95.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L204), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 위치·이동 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P13; lines=1936, 1958; scope=소개 편집 화면 기록; case=사례: P5 / T · 업무: U/R · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-2][src-127] 00:00~00:08.90 (색인 전체) / [R03 L202][src-128]; 이전 참조: [REF-7a5237a9c5d6](../SOURCE_INDEX.md#source-ref-7a5237a9c5d6) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-2_%EC%A0%84%EB%AC%B8%EA%B0%80_%EC%86%8C%EA%B0%9C_%ED%8E%B8%EC%A7%91.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L202); STEP03 전이(변경 없음): △ — 소개 폼 기록, 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P14.1; lines=1982, 2004; scope=경력 및 레슨지도 이력 추가 폼 기록; case=사례: P5 / T · 업무: U · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-2-4][src-131] 00:05 / [R03 L203][src-130]; 이전 참조: [REF-a547fa233021](../SOURCE_INDEX.md#source-ref-a547fa233021) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-2-4_%EA%B2%BD%EB%A0%A5%EA%B3%BC_%EB%A0%88%EC%8A%A8%EC%A7%80%EB%8F%84_%EC%9D%B4%EB%A0%A5_%EC%B6%94%EA%B0%80_%EC%96%91%EC%8B%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L203); STEP03 전이(변경 없음): △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P17; lines=2074, 2098; scope=기존 커리큘럼 수정 폼·가격 행 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P21; lines=2239, 2261; scope=관리 탭 경로 기록; 공개 포트폴리오 표시 직접 확인; case=사례: P11 / U · 업무: U/R · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [PS1][src-143]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [REF-58b0533fa22d](../SOURCE_INDEX.md#source-ref-58b0533fa22d) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211/11_public_profile_top.png); STEP03 전이(변경 없음): X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P22; lines=2262, 2284; scope=관리 탭·경로 기록; case=사례: P11 / T · 업무: U/R · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [R01P][src-117]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1787 | 업무 결과 동일 대상/상위 기준 | 커리큘럼 제목/시간 및 프로필 사진 일치; 고정 ID와 저장 이벤트는 보고/영상 의존; R04 POST /partners/profile/me/basic/title/ 폼 전송 기록; 비용 폼 요청 경로·본문 미확보; 결과 규칙은 제안으로 유지. | R / PROMPIE-G02 |

<a id="workflow-prompie-d"></a>

### PROMPIE-D (workflow)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 커리큘럼 삭제 및 가격 행 제거 / 확인창/실행/후속 조회 없음

근거 정확성: 확인창/실행/후속 조회 없음 / 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분 / 서로 다른 단편과 계정·등록물 연결 금지.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L270-L278); [R01 통합 기록](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P04; lines=1729, 1751; scope=기존 전문가 관리 진입 → 기본정보·위치·이력·분야 등 메뉴 기록; case=사례: P5 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV1-1][src-118] 00:00~00:05.67 (색인 전체) / [R01P][src-117]; 이전 참조: [REF-476e6078106a](../SOURCE_INDEX.md#source-ref-476e6078106a) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/1-1_%ED%94%84%EB%9E%8C%ED%94%BC_%EC%A0%84%EB%AC%B8%EA%B0%80_%ED%94%84%EB%A1%9C%ED%95%84_%EC%A7%84%EC%9E%85.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1788 | 기존 공백 | 커리큘럼 자체 삭제·가격행 제거·제공 분야 해제 각각 진입/효과 | R / PROMPIE-G06 |
| G08-1789 | 업무 완료 및 사례 결합 금지 | 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분; 실제 삭제 요청/응답 없음 | R / PROMPIE-G06 |

<a id="crud-result-summary-prompie-d"></a>

### PROMPIE-D (crud_result_summary)

**판정:** 일부 확인 · 세 상위 기준 모두 충족 미확인

기존 커리큘럼 삭제 및 가격 행 제거 / 확인창/실행/후속 조회 없음

근거 정확성: 확인창/실행/후속 조회 없음 / 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분 / 3개 상위 완료 기준 모두 충족 아님.

정의 정합성: 업무 및 결과 요약 관계/사례 구분 확인; 경로 일부의 결과는 완전성 아님

직접 원본 근거: 연결된 직접 근거 없음(기존 보고/색인 등을 참조).

**기존 정의·관측 보고 위치 (직접 원본과 구분)**

- [REF-STEP05](../SOURCE_INDEX.md#source-ref-step05) · role=result_definitions
- [LOCAL-STEP03-CRUD](../SOURCE_INDEX.md#source-local-step03-crud) · 2026-12-14_STEP03_R03_CRUD_validation_report(1).md; line_start=266; line_end=281; [P01](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png); [R04 자체검증 v0.2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7%EA%B0%9C%ED%94%8C%EB%9E%AB%ED%8F%BC_%EC%A1%B0%EC%82%AC%EC%9E%90%EB%A3%8C_%EC%9E%90%EC%B2%B4%EA%B2%80%EC%A6%9D_%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.2.md#L270-L278); [R01 통합 기록](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json)

**페이지 문맥·기존 근거 색인 (독립 속성/인과 증명 아님)**

- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15; lines=2005, 2027; scope=전문가 관리 → 제공 레슨 분야 → 음악 분류 선택; case=사례: P5 / T · 업무: C/R/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-1-1][src-132] 00:00~00:05.57 (색인 전체) / [PV2-1-2][src-133] 00:00~00:11.07 (색인 전체) / [R03 L205][src-134] / [R01P][src-117]; 이전 참조: [REF-9916002cb3a8](../SOURCE_INDEX.md#source-ref-9916002cb3a8) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-1_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%A7%84%EC%9E%85%EA%B3%BC_%ED%98%84%EC%9E%AC_%EC%84%9C%EB%B9%84%EC%8A%A4.mp4), [REF-e21388600925](../SOURCE_INDEX.md#source-ref-e21388600925) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-1-2_%EC%A0%9C%EA%B3%B5_%EB%A0%88%EC%8A%A8_%EB%B6%84%EC%95%BC_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC_%EB%AA%A9%EB%A1%9D.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P15.1; lines=2028, 2050; scope=음악 하위 목록에 보컬·랩 레슨 기존 체크 표시; case=사례: P5 / T · 업무: C/D · 조건: 로그인(보고) / 기존 전문가 계정 / 기존 등록 계정, 세부 인증·프로필 완료 미확인 / 기존 보컬·랩 분야 / 기존 분야 체크; 신규 저장 미확인; prior_locator_text=기존 근거/구간: [PV2-2][src-135] 00:07 / [R03 L205][src-134]; 이전 참조: [REF-669a9f3b0cc9](../SOURCE_INDEX.md#source-ref-669a9f3b0cc9) [위치](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/%ED%94%84%EB%9E%8C%ED%94%BC/2-2_%EC%9D%8C%EC%95%85_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EC%99%80_%EB%B3%B4%EC%BB%AC_%EB%A0%88%EC%8A%A8_%EC%84%A0%ED%83%9D_%EC%83%81%ED%83%9C.mp4), [REF-3d75a9e85dcb](../SOURCE_INDEX.md#source-ref-3d75a9e85dcb) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md#L205); STEP03 전이(변경 없음): △ — 기존 체크 목록 기록, 상위 P15 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19; lines=2122, 2144; scope=기존 랩 레슨 커리큘럼 가격 관리 화면; 공개 프로필 조회 보고; case=사례: P10 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.1; lines=2145, 2167; scope=기존 커리큘럼 가격 행 관측 기록; 추가·제거 버튼은 R04 별도 재점검; case=사례: P10 / T · 업무: C/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 개별 상태 미확인 / 기존 랩 레슨 커리큘럼 가격 행 / 레슨 비용 변경 사례; prior_locator_text=기존 근거/구간: [P10V][src-141] 00:21 / [R01P][src-117]; 이전 참조: [REF-b3d6c701b849](../SOURCE_INDEX.md#source-ref-b3d6c701b849) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-10_R04_%ED%94%84%EB%9E%8C%ED%94%BC_MVP5%EB%8B%A8%EA%B3%84_%EC%8B%A4%EC%A0%9C%EC%A7%84%ED%96%89_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P19.3; lines=2193, 2215; scope=삭제 버튼 표시 보고, 실제 확인 화면 미관측; case=사례: U / U · 업무: D · 조건: 미확인 / 미확인 / 미확인 / 미확인 / 미확인; prior_locator_text=기존 근거/구간: [R01P][src-117] / [F][src-009]; 이전 참조: [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json), [S01](../SOURCE_INDEX.md#source-s01) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/PAGE-TRANSITION-CHECKLIST.md); STEP03 전이(변경 없음): X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측
- [LOCAL-STEP04-INDEX](../SOURCE_INDEX.md#source-local-step04-index) · page_id=PROMPIE-P16; lines=2051, 2073; scope=레슨 소개 → 기존 커리큘럼 수정 진입 보고; case=사례: P11 / T · 업무: C/R/U/D · 조건: 로그인(보고) / 기존 지정 전문가 / 인증·프로필 전체 완료 미확인 / 기존 프로필/랩 레슨 커리큘럼 / 제목·FAQ 같은값, 비용 화면 관찰; prior_locator_text=기존 근거/구간: [P11V][src-121] 00:35~00:49 / [R01P][src-117]; 이전 참조: [REF-5e72dd133a2a](../SOURCE_INDEX.md#source-ref-5e72dd133a2a) [위치](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%EB%85%B9%ED%99%94_v0.1.mp4), [REF-405a09eb8418](../SOURCE_INDEX.md#source-ref-405a09eb8418) [위치](https://github.com/ik-e/chaja-you/blob/a57b14c66e69e1a2b14b3f710325565f82da3a81/docs/artifacts/research/platform-reference-20261212/prompie.json); STEP03 전이(변경 없음): △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인

| 공백 ID | 미확인 정보 | 이유 | 처리 분류/후속 묶음 |
| --- | --- | --- | --- |
| G08-1790 | 업무 결과 동일 대상/상위 기준 | 삭제 대상 후보는 기존 커리큘럼, 행 삭제와 구분; 실제 삭제 요청/응답 없음; 결과 규칙은 제안으로 유지. | R / PROMPIE-G06 |

## REF07/08 후속 검토 (기존 미해결 사항)

| ID | 대상 | 해석/한계 | 후속 |
| --- | --- | --- | --- |
| V07-09 | TALING-C-RES01, TALING-C-RES02, TALING-C-RES03, TALING-R-RES01, TALING-R-RES02, TALING-R-RES03, TALING-U-RES01, TALING-U-RES02, TALING-D-RES01, SOOMGO-C-RES01, SOOMGO-C-RES02, SOOMGO-R-RES01, SOOMGO-R-RES02, SOOMGO-U-RES01, SOOMGO-U-RES02, SOOMGO-U-RES03, SOOMGO-D-RES01, SOOMGO-D-RES02, PROMPIE-C-RES01, PROMPIE-C-RES02, PROMPIE-C-RES03, PROMPIE-R-RES01, PROMPIE-R-RES02, PROMPIE-U-RES01, PROMPIE-U-RES02, PROMPIE-U-RES03, PROMPIE-U-RES04, PROMPIE-D-RES01, PROMPIE-D-RES02, PROMPIE-D-RES03, MULE-C-RES01, MULE-C-RES02, MULE-R-RES01, MULE-U-RES01, MULE-D-RES01, HIPHOPPLAYA-C-RES01, HIPHOPPLAYA-C-RES02, HIPHOPPLAYA-R-RES01, HIPHOPPLAYA-U-RES01, HIPHOPPLAYA-D-RES01, HIPHOPLE-C-RES01, HIPHOPLE-C-RES02, HIPHOPLE-C-RES03, HIPHOPLE-R-RES01, HIPHOPLE-U-RES01, HIPHOPLE-D-RES01 | REF06의 46개 resolved evidence_id S20~S25 검증; REF05/06 원본은 보존. REF07은 유효 출처 ID 참조. | 오버레이 적용 및 근거 역할 재확인; 원본 불변. V07-06은 누락 조회 제어 정의 후보, 팀 승인 후 ID 부여. V07-09는 이미 정정된 46건이며 중복 오류 금지. |
| J08-13 | PROMPIE-T033, PROMPIE-T039 | followup_id=J08-13; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T033, PROMPIE-T039; page_ids=PROMPIE-P19.1; packages=PROMPIE-G04, PROMPIE-G05; operation_id=PROMPIE-C; fragment=P10/P11 새 커리큘럼/가격행 버튼 후보; interpretation=도착 미확인; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |
| J08-14 | PROMPIE-T005, PROMPIE-T025 | followup_id=J08-14; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T005, PROMPIE-T025; page_ids=PROMPIE-P05, PROMPIE-P04; packages=PROMPIE-G02, PROMPIE-G03; operation_id=PROMPIE-R; fragment=P5/R05 기존 관리 조회; interpretation=독립 분기·사례 또는 누락 전이; 연속 연결 미입증; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |
| J08-15 | PROMPIE-T035, PROMPIE-T049 | followup_id=J08-15; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T035, PROMPIE-T049; page_ids=PROMPIE-P19.1, PROMPIE-P04; packages=PROMPIE-G05, PROMPIE-G07; operation_id=PROMPIE-R; fragment=P10/P11 공개/가격 조회; interpretation=독립 분기·사례 또는 누락 전이; 연속 연결 미입증; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |
| J08-16 | PROMPIE-T007, PROMPIE-T043 | followup_id=J08-16; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T007, PROMPIE-T043; page_ids=PROMPIE-P05, PROMPIE-P04; packages=PROMPIE-G02; operation_id=PROMPIE-U; fragment=P11 기존 제목/FAQ 같은 값 재저장(독립 구역); interpretation=독립 분기·사례 또는 누락 전이; 연속 연결 미입증; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |
| J08-17 | PROMPIE-T044, PROMPIE-T049 | followup_id=J08-17; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T044, PROMPIE-T049; page_ids=PROMPIE-P20, PROMPIE-P04; packages=PROMPIE-G02, PROMPIE-G07; operation_id=PROMPIE-U; fragment=P11 기존 제목/FAQ 같은 값 재저장(독립 구역); interpretation=독립 분기·사례 또는 누락 전이; 연속 연결 미입증; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |
| J08-18 | PROMPIE-T040, PROMPIE-T041 | followup_id=J08-18; category=REF07 인접 전이 점검; definition_ids=PROMPIE-T040, PROMPIE-T041; page_ids=PROMPIE-P19; packages=PROMPIE-G05, PROMPIE-G06; operation_id=PROMPIE-D; fragment=가격 행 제거/커리큘럼 삭제 후보; interpretation=도착 미확인; route=C; next=같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. | 같은 사례인지, 상하위 화면 문맥/별도 분기/누락 전이인지 기존 근거 대조. 실제 연속 경로 미입증이면 분리/공백 유지; 새 전이 추정 금지. |

