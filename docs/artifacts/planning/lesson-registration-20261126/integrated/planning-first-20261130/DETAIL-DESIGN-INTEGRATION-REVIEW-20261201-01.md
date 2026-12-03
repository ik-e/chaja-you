# 팀원별 상세 설계 1차 통합 검증 — 2026-12-01

**R01/TASK-058 · 최종 공통 기준선 확인 완료, 상세 교차 검증 착수 · 1차 결과 / 후속 상세 보완·직접 합의 대기**

[BASE](https://github.com/ik-e/chaja-you/blob/8bc46501a6523fee68ab0860c0206d2a9aa824bf/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json) · [PR #69](https://github.com/ik-e/chaja-you/pull/69) 및 기존 TASK-060~063 재사용. 사용자 최종 확인은 공통 설계와 상세 검증 착수에 한정. 공통 기준선 변경·제품 재개 승인 아님.

## 1. 담당별 상태

| 담당 | 기존 확인/합의 | 남은 검토 |
| --- | --- | --- |
| R02 HOLD_WITH_EXISTING_PARTIAL_AGREEMENTS | PR69 R1 HOLD, 후속 저장 9사례 및 크몽 재준비 인수 보고. PR70/71/72 merged 확인. 최신본 한 행, 반영본 정확 대상/확인값, 원본 총액·환산 단위, 수락 전 재준비 및 기존 입력 보호, 명령 키/영수증 계약의 기존 합의 방향. | H4/H5 공통 계약, 최초 저장과 목록 의미, 참조/삭제 및 명령 영수증 상세·로컬 복구·실제 readback, SV 전체 관측 근거 대조. |
| R03 SAMPLE_COMMON_ACK_DETAIL_CHANGE_REQUIRED_AND_HOLD | PR69 e1be6b7, 저장·심사 제출 사례 공통 ACK, 본인 설계 CHANGE_REQUEST 2건 문서 보완, IF DETAIL_DELEGATED/HOLD. 최신본 한 행/정확 필드별 반영, 명령 처리·시도·목표 판정·관측 구별. 보고된 API 15/15·시험 명세 46/46·SQLite 35·IF03 예시, 이전 r03-app 210은 해당 근거. | 첫 저장/확정 상태 대응, 삭제 수락·정리·참조 경계, H4/H5 공통 계약, 저장 방식, T07/T09, 실제 HTTP/회귀 및 상세 교차 검증. |
| R04 R1_SAMPLE_MIXED_DETAIL_CHANGE_REQUIRED_AND_HOLD | R04 소유 문서 R1 표본 ACK 2, DETAIL_DELEGATED 4, HOLD 1. 공식 PR69 최신 전체 결과 미확인. 인증/승인 분리, 수락 불명과 외부 접수 불명 구별, 반영본 유지, 로컬·서버 복원 분기, 기존 초안 제출, 직접 안내 mock. | OV07 정상 편의성 비저하·동일 내용 비교·권한/정확 사본 정리; SNS 명시 공유 동의 및 미확인 시 개별 로그인/안내, 최신본 선택·정확 제출 전용 효과 및 삭제 경합 화면, 나머지 전체 흐름 및 SV 관측 검토. |
| R05 HOLD_NO_LATEST_DIRECT_ACK | R01 전달 R1 HOLD. r05/product-kmong 52fe04091c4586f1e9aaa00058849b115bf9a39d, r05/product-remote cdaf044604c27256e55b25b2396e4171029322d1 branch head 확인. 최신 통합 검토 원본/직접 ACK 미확인. 이전 R01 처리 기록은 23/28 직접 기능 근거, 외부 동일 쓰기 불명 금지 및 실제 지원/허용 HOLD를 보존. | 실제 정확 목표/권한/대행 허용/독립 readback·인증 격리/폐기 및 공유 조건, IF04/05/06/08 외부. branch 소스·제품 시험은 이번 미실행. |

R02 PR #70~72 병합 확인. R03 최신 직접 검토 및 R04 소유 R1 표본 기록 확인. R05 최신 직접 ACK 미확인. 과거 본문 누적·전체 값 반영은 R02/R03에서 이미 문서 보완되었으므로 중복 결함 등록하지 않음.

## 2. 발견 사항 및 처리

### DI01 첫 저장 레슨 식별과 최초 확정의 의미 대응 — CHANGE_REQUEST_DETAIL

- 발견: 기준선 B-020은 첫 유효 저장 시 레슨 식별·소유 단위 성립, ST12 NEW→ACTIVE; 편집본만 있고 최신본 없음 가능. R03 API·Store·SQL 초안은 첫 임시저장에 ID/NEW_EDIT만, 첫 확정 B.SAVE_NEW에서 OBJ.LESSON 생성, management_state absent iff latest_revision NULL로 기술.
- 적용 기준/권장 처리: R03의 absent/managed가 최신본 부재/확정본 관리 목록 필터라면 이를 ST12 존재/삭제의 의미로 매핑하지 말 것. 레슨 식별·소유 및 편집본 보존은 첫 유효 저장, 최신본 존재는 첫 명시 확정. 목록에서 미확정 초안을 별도 분리할 수 있으나 레슨 자체 부재로 간주하거나 마지막 편집본 삭제로 자동 제거 금지. 새 개념/enum 강제 없음.
- 검증 조건: 첫 임시저장→동일 lesson_id의 DRAFT PRESENT/LATEST ABSENT, 서버 재접속/다른 기기 목록·권한 확인 가능. 첫 확정→동일 ID LATEST PRESENT. 초안만 있는 레슨의 내부 삭제·정리 및 권한 조건 표현 가능.
- 차단: 식별·생애주기 의미 대응과 초안만 있는 레슨의 삭제/목록 경로; 다른 독립 검토 계속.
- 담당·IF: R02, R03, R04 / IF-01, IF-02
- 근거: C03, D03, O07, O08, O09, B-020, B-021, B-023, ST12, ST13, US10, US12 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-A](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json) · [R03-D](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_sqlite_schema_draft.sql) · [R03-P](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_%EA%B3%84%EC%95%BD.md)

### DI02 H4/H5 레슨 기반 준비 입력 및 H7 고정 근거 — R01_CONTRACT_PROPOSAL

- 발견: R02·R03·R04의 두 필드 쌍 합의가 기록되어 있으나 현재 채택 WIRE의 H4/H5는 source_id/기존 RegistrationInput·PreparationEdit 기반. 제품 공통 스키마·API에 채택 미반영. 이전 기록의 불변 전체 버전 참조 표현은 현행 최신본 1행과 혼동 가능.
- 적용 기준/권장 처리: 기존 합의대로 lesson_id+lesson_revision을 레슨 기반 준비에 쌍으로 사용(둘 다 생략은 기존 원문 기반 경로만, 하나만 400). owner·정확 현재 확정본·기준 source/레슨 일치 검증. H5 수락 전 최신 버전 선택은 해당 목표만 새 준비·이전 영향 승인/바인딩 무효; 같은 source와 호환 답변/재준비 규칙 보존. H7은 실제 수락 입력/정확 버전 식별·digest·범위 고정, 이후 최신본 교체로 과거 본문 누적/가변 참조 사용 금지. 기존 H4/H5 계약 파일 수정/채택은 R01 별도 결정.
- 검증 조건: 레거시 쌍 없음, 쌍 불완전, 타 소유/구버전/원문 불일치, 수락 전 r3→r4 준비(기존 승인 사용 불가), 수락 후 교체(승인 입력 유지), 늦은 이전 준비 결과 배제; 기존 route/DTO 호환 회귀. 원문 SourceView는 정확한 승인 입력 확보와 정합해야 함.
- 차단: H4/H5/H7 변경이 필요한 레슨 기반 등록 준비 및 관련 API/DB/UI; 독립 저장/조회 검토 가능.
- 담당·IF: R01, R02, R03, R04 / IF-01, IF-02, IF-03
- 근거: C03, C04, CP-06, CP-10, IF-03 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-S](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) · [R03-P](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_%EA%B3%84%EC%95%BD.md) · [WIRE](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json)

### DI03 새 레슨 초안 목록 ACT 귀속 — RESOLVED_BY_EXISTING_COMMON_MAPPING

- 발견: R03 G7 listLessonDrafts ACT 귀속 대기. 현행 공통 B-101은 유효 편집본 목록/저장 편집본 조회 요청, B-102 제공 결과; B10 권한 확인과 편집 기준 선택 포함.
- 적용 기준/권장 처리: listLessonDrafts는 B-101/A-008/B-102의 목록 문맥에 매핑. readDraft 및 복귀는 B10에서 재사용, B-028은 사용자 선택 후 편집 기준. B09/B-007/008 일반 레슨 목록과 구별. 새 공통 ACT/사용자 스토리 추가 없음.
- 검증 조건: HV-27의 소유 범위·유효 서버 편집본·페이지/목록-복귀 정합 및 다른 기기에서 정확 DRAFT 조회 확인. R03/R04 기존 상세 trace 갱신 및 직접 확인.
- 차단: 공통 귀속 판단 해소; 담당 trace·실제 시험만 잔여.
- 담당·IF: R03, R04, R02 / IF-01, IF-02
- 근거: US11, B10, B-101, A-008, B-102, B-028, US07, B09, B-007, B-008 · [R03-T](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_%EC%96%91%EB%B0%A9%ED%96%A5_%EC%B6%94%EC%A0%81.md) · [R03-A](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json) · [R04-C](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%ED%81%AC%EB%AA%BD%EC%8B%AC%EC%82%AC%EC%A0%9C%EC%B6%9C_%EB%B3%B5%EC%9B%90%EA%B2%B0%EA%B3%BC%ED%99%94%EB%A9%B4_%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84_%EB%B0%8F_%EA%B3%B5%ED%86%B5%EC%84%A4%EA%B3%84%EA%B2%80%ED%86%A0.md)

### DI04 내부 삭제와 경합·정리·보존 상태의 구현 대응 — CHANGE_REQUEST_DETAIL

- 발견: R03 assessRetirement는 진행 업무 blocker/impact_ref, retireLesson은 409 및 managed→retired, 최신 확정본/등록본 보존·초안 discarded 표현. 기존 정확 범위/권리 재검사는 긍정. 그러나 사용자 삭제 확인 이후 신규 충돌 수락 제한, 수락 후 정리 불명, 보존 기록과 활성 저장본의 구별, 초안만 있는 레슨 삭제 조건이 명시 충분하지 않음. SQL absent iff latest_revision NULL은 draft-only 관리 종료에 영향.
- 적용 기준/권장 처리: 삭제 의사 확인 뒤 정확 충돌 신규 수락 제한과 안전 종료/참조 보호를 수락 전에 검사. 수락 이후 필수 정리 완료 확인 전 완료 금지; 원자 완료라면 중간 상태 구현 강제 없음, 비원자/불명이라면 pending 의미 표현. 논리 삭제된 활성 저장본의 일반 접근/관리 종료와 필요 최소 기록 보존을 구별, 전체 본문 보존 일반화 금지. 외부 효과 없음. 실제 권한 상실 즉시 접근·효과 차단.
- 검증 조건: 동시 신규 수락/삭제 경합, draft-only 삭제, 정리 실패/불명, 필요한 참조 보호, 미수락 거부 후 제한 재평가, 외부 삭제 0, 논리 삭제 후 활성 조회 불가; RV-01~14의 조건/추가 반례 및 실제 API/DB 검증.
- 차단: 삭제/관리 종료의 미해결 교차 계약 및 보존/파기; H04 법적 상세 별도.
- 담당·IF: R02, R03, R04 / IF-01, IF-02, IF-08
- 근거: C06, CP-11, CP-12, EP11, OV06, OV07, K-025, G-016, G-017, G-021, ST11, ST12, ST13, ST14 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-A](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json) · [R03-D](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_sqlite_schema_draft.sql) · [R03-P](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_%EA%B3%84%EC%95%BD.md)

### DI05 조건부 로컬 저장·복구와 명시 임시저장 결과 — DETAIL_HOLD

- 발견: 세 담당의 세대 비교, 같은 기기 양쪽 변경 시 선택, 다른 기기 서버본, 자동 병합 금지, 새 작성분 보호 방향 일치. R03 saveDraft는 영수증 없는 세대 비교/keepalive 잠정, R02 명시 임시저장 영수증 적용 범위 협의, R04 3초/30초 제안. 동일 내용/늦은 응답·오프라인·용량/권한·사본 정리 및 사용자 부담 실측 없음.
- 적용 기준/권장 처리: OV07에 맞춰 정상 추가 확인 없음, 진짜 충돌만 선택, 정확 서버 결과와 작성분 대응, 새 작성분 보호. 자동저장과 명시 요청 의미·결과 표현을 확인하고 저장 실패/불명 시 기존 유효본 보호. 매체·간격·keepalive 제한·명령 키/영수증 적용 방식은 상세 합의. 30일 영수증 잠정 계약을 로컬 데이터 보존 기간에 일반화 금지.
- 검증 조건: R02 S01~09, FR L01~15, 실제 제품 HV 및 UI 시나리오: 저장·불명·실패·충돌·오프라인·새 입력/늦은 응답·다른 기기·권한/로그아웃·정상 흐름 편의성 비교. 상세 실현/안전/편의성 미확인 시 서버 경로만.
- 차단: 로컬 복구·자동저장 상세 활성 및 이에 의존한 UI/API; 기존 명시 서버 저장·조회 계약의 독립 검토 가능.
- 담당·IF: R02, R03, R04 / IF-01, IF-02, IF-07, IF-08
- 근거: C03, C07, SC01, OV07, B-104, B21, EP04, EP08, SV-C-040 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-S](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) · [R03-A](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json) · [R04-F](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%EB%A0%88%EC%8A%A8%EB%93%B1%EB%A1%9D%EC%A7%80%EC%9B%90_%EC%82%AC%EC%9A%A9%EC%9E%90%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84.md) · [R04-C](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%ED%81%AC%EB%AA%BD%EC%8B%AC%EC%82%AC%EC%A0%9C%EC%B6%9C_%EB%B3%B5%EC%9B%90%EA%B2%B0%EA%B3%BC%ED%99%94%EB%A9%B4_%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84_%EB%B0%8F_%EA%B3%B5%ED%86%B5%EC%84%A4%EA%B3%84%EA%B2%80%ED%86%A0.md)

### DI06 SNS 인증 재사용 UI의 조건 명시 — CHANGE_REQUEST_DETAIL_AND_EXTERNAL_HOLD

- 발견: R04 SFL-002 AG06은 SNS 1회·총 4회 잠정 그림, AG05 격리 업무 세션과 긴장 및 실제 지원 미확인 표기. 공통 기준의 별도 정확 범위 명시 동의·허용/보안/권한 검증 단계가 모의 흐름에 명확하지 않음.
- 적용 기준/권장 처리: 사용자 직접 인증 기본. 정확 같은 사용자·목적/플랫폼/계정/업무·기간 공유 동의와 조건 검증을 별개로 표현; 미동의/불명/지원 미확인이면 개별 직접 인증 또는 허용된 안내. 로그인 횟수 보장 금지, 업무 승인 독립, viewer/세션/폐기 분리. 실제 SNS 공유 비활성.
- 검증 조건: 동의 없음/거절/변경·지원 미확인·권한 상실·뷰어 분리와 폐기 구별. owner/generation/expiry/single-use·same-origin·grant URL/로그 금지. 담당 직접 검증 전 mock only.
- 차단: SNS 공유 및 외부 세션 경로, 실제 인증/실행 HOLD.
- 담당·IF: R04, R05, R03 / IF-04, IF-05, IF-06, IF-08
- 근거: C02, CP-13, CP-14, W05-Q08, W05-Q09, H02, OV07 · [R04-F](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%EB%A0%88%EC%8A%A8%EB%93%B1%EB%A1%9D%EC%A7%80%EC%9B%90_%EC%82%AC%EC%9A%A9%EC%9E%90%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84.md) · [R04-M](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%ED%99%94%EB%A9%B4%EB%8F%99%EC%9E%91_%ED%94%84%EB%A1%9C%ED%86%A0%ED%83%80%EC%9E%85_%EB%94%94%EC%8A%A4%EC%BD%94%EB%93%9C%EA%B3%B5%EC%9C%A0_%EC%9A%94%EC%95%BD.md) · [R05-R](https://github.com/ik-e/chaja-you/blob/8bc46501a6523fee68ab0860c0206d2a9aa824bf/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.md) · [R03-S](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md)

### DI07 기존 크몽 초안 제출의 목표·정확 독립 근거 — DETAIL_HOLD

- 발견: R04 R1 CR05 별도 Case 질문, R02 합성 r3→r4 재준비와 승인 대기/접수 조회 후보, R03·R04 불명 재제출 금지 일치. 현재 공통 OV06/US35에 제출 전용 목적 조건부 반영. 실제 이번 제출과 정확 대상의 인과·권한/지원·접수 증거 미확인.
- 적용 기준/권장 처리: R04 OD04는 기존 US35/H06/X05 재사용으로 처리; 신규 생성/불필요 SAVE 자동 수행 금지. R02의 '승인 대기'도 정확 이번 제출의 충분한 독립 근거인지 검증 전 완료 근거 아님. 수락 전 재준비 정상 사례와 수락 후 응답 유실 별개, 접수/승인/공개/반영 구별; 미확인 효과 UNKNOWN 및 재쓰기 0. 실제 목표 ID/허용 H06 HOLD.
- 검증 조건: 합성 20만원/4회/60분, 회당 환산 5만원이 플랫폼 총액을 대체하지 않음; r4 새 승인 입력 및 준비 세대; 기존 임시상품 정확 대상 선택, 접수 이전 기존 상품 존재만→UNKNOWN, 접수만→반영 변경 없음; 실제 허용·독립 조회 R05.
- 차단: 실제 외부 제출/확인 및 관련 계약; 내부 재준비 검증은 DI02 범위.
- 담당·IF: R02, R03, R04, R05 / IF-03, IF-04, IF-05, IF-08
- 근거: C01, C05, US35, H06, X05, OV06, CP-02, CP-07 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-S](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) · [R04-C](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%ED%81%AC%EB%AA%BD%EC%8B%AC%EC%82%AC%EC%A0%9C%EC%B6%9C_%EB%B3%B5%EC%9B%90%EA%B2%B0%EA%B3%BC%ED%99%94%EB%A9%B4_%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84_%EB%B0%8F_%EA%B3%B5%ED%86%B5%EC%84%A4%EA%B3%84%EA%B2%80%ED%86%A0.md) · [R04-F](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%EB%A0%88%EC%8A%A8%EB%93%B1%EB%A1%9D%EC%A7%80%EC%9B%90_%EC%82%AC%EC%9A%A9%EC%9E%90%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84.md) · [R05-R](https://github.com/ik-e/chaja-you/blob/8bc46501a6523fee68ab0860c0206d2a9aa824bf/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.md)

### DI08 검증·서비스 기준 및 직접 합의의 범위 — HOLD_VERIFICATION

- 발견: R03 이전 trace 15/15 API·46/46 시험·35 SQLite, T07/T09 직접 시험 없음, R02 문서 54개 및 사례, R04 mock, R05 이전 mock 근거. SV 7개 R03 관측 계획은 보고, 다른 담당 최신 전수 검토 미확인. PR70~72 병합은 확인하나 제품 재개 승인이나 최신 계약 일치 증명 아님.
- 적용 기준/권장 처리: 각 IF 제공자·영향 소비자 직접 구간 판정, 기존 근거 동일 범위 재사용. 설계 검사/모형/제품/실제 플랫폼/사용자 평가 구별. T07/T09 외부 HOLD, SV 실제 평가 HOLD. 구현 재개 조건은 별도 R01 판단; 공통 전체 수정 또는 독립 구간 전체 중단 불필요.
- 검증 조건: 각 팀 4개 검토 범위의 최신 근거, 정확 입력/출력·정상/오류/불명·영향 및 보류, 관련 SV 관측 계획; 실제 mock 재개 전 코드 기준/시험 범위·회귀·병합 정합 확인.
- 차단: 미검증 상세 계약과 시험에 직접 의존하는 구현/효과; 실제 실행·평가 전면 미승인.
- 담당·IF: R01, R02, R03, R04, R05 / IF-01, IF-02, IF-03, IF-04, IF-05, IF-06, IF-07, IF-08
- 근거: C08, H07, SV-C-038~044, IF-08 · [R02](https://github.com/ik-e/chaja-you/blob/8cfc5f6562a30f0c8a3b015e2d6850b35b0f9f4c/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) · [R03-S](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) · [R03-T](https://github.com/ik-e/chaja-you/blob/e1be6b78ffd27536acbe6e9305d177d301650c5b/docs/members/R03/workspace/test/2026-11-30_R03_%EC%96%91%EB%B0%A9%ED%96%A5_%EC%B6%94%EC%A0%81.md) · [R04-C](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/members/R04/workspace/2026-12-01_R04_%ED%81%AC%EB%AA%BD%EC%8B%AC%EC%82%AC%EC%A0%9C%EC%B6%9C_%EB%B3%B5%EC%9B%90%EA%B2%B0%EA%B3%BC%ED%99%94%EB%A9%B4_%ED%9D%90%EB%A6%84%EC%84%A4%EA%B3%84_%EB%B0%8F_%EA%B3%B5%ED%86%B5%EC%84%A4%EA%B3%84%EA%B2%80%ED%86%A0.md) · [R05-R](https://github.com/ik-e/chaja-you/blob/8bc46501a6523fee68ab0860c0206d2a9aa824bf/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.md)

## 3. IF별 연결 검토

| 계약 | 담당 | 판정/남은 영향 |
| --- | --- | --- |
| IF-01 | R03→R04 | PARTIAL_DETAIL_REVIEW — 저장/명령 응답 기존 합의 재사용; 초안 목록 귀속 해소. 삭제/충돌/복구 UI·H4/H5 미채택. |
| IF-02 | R02→R03 | PARTIAL_DETAIL_REVIEW — 최신본 1행, 명령 키·영수증 원자성 기존 합의. 최초 저장/삭제/수락 근거·자동저장 상세 검토. |
| IF-03 | R02→R03 | PARTIAL_COMMON_CONTRACT_HOLD — 기존 PrepareInput·Issue JSON Pointer·정확 준비 세대 예시 합의 재사용; H4/H5 공통 입력 채택 대기. |
| IF-04 | R05→R02 | HOLD_EXTERNAL_SEGMENT — 정확 실제 대상/효과/지원 및 대행 허용, 공유 영향 근거 미확인. |
| IF-05 | R05→R03 | HOLD_EXTERNAL_SEGMENT — 기존 runtime/coordinator 모의 근거 재사용, 실제 제출/권한/독립 관측·정리 조건 미확인. |
| IF-06 | R05→R03/R04 | HOLD_EXTERNAL_SEGMENT — 직접 인증/승인 분리 ACK 범위 재사용. 공유/세션 폐기/실제 권한 HOLD. |
| IF-07 | R02→R04 | PARTIAL_DETAIL_REVIEW — 기존 필드/단위/JSON Pointer 및 복원 방향 일치, 안전/편의 및 사본 정리/간격 상세 미결. |
| IF-08 | R03→R02/R04/R05 | PARTIAL_INTERNAL_EXTERNAL_HOLD — 내부 명령·불명 응답 일부 합의, 정확 삭제 경합·로컬 복구 및 외부 증거 미결. |

## 4. 후속 순서

| 순서 | 검토 | 처리 |
| --- | --- | --- |
| 1 | R01 기존 의미 대응 및 상세 변경 요청 | DI01, DI03, DI04 — DI03 공통 귀속은 해소, 나머지 담당 상세 검증. 공통 기준 변경 없음. |
| 2 | R01 공통 제품 계약 변경 판단 | DI02 — 기존 3담당 합의안에 대한 채택 판단 및 정확 source/최신본·H7 고정 근거 검증. 신규 구현 승인 아님. |
| 3 | R02/R03/R04 내부 상세 교차 검증 | DI05, DI04 — 독립 명시 저장/조회 구간의 기존 합의와 추가 필수 시험 확인. 미검증 자동/로컬 활성 금지. |
| 4 | R05 관련 외부 계약과 전원 검토 | DI06, DI07, DI08 — 외부 HOLD 유지, 기존 배정·가용성 유지. 공통 충돌만 환류. 실제 구현 재개 별도. |

## 5. 서비스 기준 및 검증 한계

SV-C-038~044: R03 관측 계획 7개 연결 확인; 전체 담당 직접 검토·실제 평가 미완료. 로컬 지원은 실현 가능/안전/편의성 비저하 검증 전 비활성. 전체 서비스 실제 평가와 운영 활성 없음.

| 원장 검사 | 결과 |
| --- | --- |
| 기준선 고정 및 사용자 확인 | PASS |
| 기존 담당 4명·근거 참조 | PASS |
| 8개 IF 대응 | PASS |
| 발견 사항과 승인/보류 구별 | PASS |
| 서비스 기준 및 외부 HOLD 유지 | PASS |
| 기존 업무·미완료 경계 | PASS |

- R01의 최초 교차 문서 검토. 각 팀원 전체 산출물·최신 직접 ACK 및 8개 IF 전부 완료 아님.

- R02/R03/R04 상세 표본 원문과 PR 기록 대조; R05 최신 branch head 및 R01 전달 기록만 확인, R05 최신 소스/시험/실제 외부 검증 미수행.

- R03·R02 기존 검사 수는 담당 보고 범위이며 이번 직접 제품 CI·HTTP·DB·브라우저·법적·SV 성과 평가를 실행하지 않음. PR70~72 병합만으로 구현 재개 허가 아님.

- 새 TASK/PR·팀원 원본/main 수정, 외부 실행/활성, R01의 제품 계약 채택/구현 재개 승인 없음. 기존 기준선 유지.

[정형 검증 원장](detail-design-integration-review-20261201-01.json)
