# 숨고 — 페이지 및 전이 정의표

기준: 2026-12-14 REF-STEP08, [R01 HRESP-20261214-01](https://github.com/ik-e/chaja-you/blob/main/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md), [기존 형식](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/page-crud/FORMAT.md). **팀 교차 검증용 레퍼런스: 미해결 공백 유지, 신규 실행·승인 없음.**

[전이도](01-page-flow.md) · [페이지 및 전이 정의표](02-page-transition.md) · [입력 폼 및 제약 정의표](03-input-constraints.md) · [정의별 근거](04-evidence.md) · [전체 안내](../README.md)

## 1. 페이지·하위 화면 및 접근 상태

공식 ID와 추가 후보를 구분한다. 주소는 기록된 값/패턴이며 현재 접속 성공의 증명이 아니다. 실제 관측 조건과 필요 조건은 별도 열이다.

| 페이지 ID | 화면/구분 | URL·진입 위치 | 실제 관측 사례 (별도) | 필요 접근 조건 | 범위·한계 | 전이·폼 참조 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-P01 | 대표 홈 · 페이지 | https://soomgo.com/ | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드<br>S14 · R05 SOOMGO-P01: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 로그인 고수용 GNB와 계정 메뉴 진입 기록; 고객/고수 신규 가입 구분 필요 | 진입: 기록 없음<br>출발: SOOMGO-T001<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P01](04-evidence.md#page-soomgo-p01) · 일부 확인<br>공백 G08-0913, G08-0914, G08-0915, G08-0916 |
| SOOMGO-P01.1 | 고수 계정 메뉴 · 메뉴 | 부모 SOOMGO-P01 · P01 고수 계정 메뉴 | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드<br>S14 · R05 SOOMGO-P01.1: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 고수 계정 메뉴 → 고객 전환 기록; 기존 계정 모드 전환, 최초 고수 등록 아님 | 진입: SOOMGO-T001<br>출발: SOOMGO-T002<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P01.1](04-evidence.md#page-soomgo-p01-1) · 일부 확인<br>공백 G08-0917, G08-0918, G08-0919, G08-0920 |
| SOOMGO-P02 | 로그인 화면 후보 · 페이지 후보 | URL/진입 위치 미확인 | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 SOOMGO-P02: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 실제 비로그인/만료 후 복귀 미확인; 로그인 방식 보고만으로 실경로 확정 금지 | 진입: 기록 없음<br>출발: SOOMGO-T005<br>폼: 폼 존재/규격 미확인 | [SOOMGO-P02](04-evidence.md#page-soomgo-p02) · 미확보<br>공백 G08-0921, G08-0922, G08-0923, G08-0924 |
| SOOMGO-P03 | 고객 모드 홈 · 페이지 | 부모 SOOMGO-P01.1 · P01.1 고객 전환(11/24) | S08 · S24C / D: 로그인=로그인 / 계정=기존 계정(고수 전환 가능) / 준비=최초 고수 준비 상태 미확인 / 등록물=고객 받은 견적 표시; 레슨 등록물 미확인 / 기타=고객 모드·고수전환 메뉴<br>S14 · R05 SOOMGO-P03: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | STEP05 실제 고객 받은 견적 화면으로 수정. 03_customer_home.png는 고수 GNB가 남아 있어 고객 화면 근거 제외. R05 모드 사례와 분리.<br>고객 모드 받은 견적 화면과 고수 전환 진입점; 고객에서 고수 전환 가능한 기존 계정 사례 | 진입: SOOMGO-T002<br>출발: SOOMGO-T003<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P03](04-evidence.md#page-soomgo-p03) · 일부 확인<br>공백 G08-0925, G08-0926, G08-0927, G08-0928, G08-0929 |
| SOOMGO-P03.1 | 고객 계정 메뉴 · 메뉴 | 부모 SOOMGO-P03 · P03 고객 계정 메뉴 | S08 · S24C / D: 로그인=로그인 / 계정=기존 계정(고수 전환 가능) / 준비=최초 고수 준비 상태 미확인 / 등록물=고객 받은 견적 표시; 레슨 등록물 미확인 / 기타=고객 모드·고수전환 메뉴<br>S14 · R05 SOOMGO-P03.1: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 고수 전환 버튼 직접 확인; 선택 후 고수 홈 복귀는 기존 보고; 최초 고수 계정에는 적용 여부 미확인 | 진입: SOOMGO-T003<br>출발: SOOMGO-T004<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P03.1](04-evidence.md#page-soomgo-p03-1) · 이전 직접 기록(재판독 제한)<br>공백 G08-0930, G08-0931, G08-0932, G08-0933 |
| SOOMGO-P04 | 최초 고수 준비 화면 후보 · 페이지 후보 | URL/진입 위치 미확인 | S08 · U / U: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 / 기타=미확인<br>S14 · R05 SOOMGO-P04: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 최초 고수 등록 화면 미확인. 기존 고수 전환을 신규 등록으로 취급하지 않음.<br>11/24 고수 등록 안내 캡처 색인 존재; 신규 계정에서 준비 완료 흐름 미확인; 13_become_gosu_landing.png 재판독 필요 | 진입: 기록 없음<br>출발: SOOMGO-T006<br>폼: 폼 존재/규격 미확인 | [SOOMGO-P04](04-evidence.md#page-soomgo-p04) · 미확보<br>공백 G08-0934, G08-0935, G08-0936, G08-0937, G08-0938 |
| SOOMGO-P05 | 고수 요청·견적 홈 · 페이지 | 부모 SOOMGO-P03.1 · P03.1 고수 전환(11/24) | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드<br>S14 · R05 SOOMGO-P05: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | R03 /requests/received 보고와 R05 대표 홈 고수 모드 기록은 별개. 모드 전환과 주소 이동을 동일 규칙으로 확정 금지.<br>고수 전환 후 요청·견적 홈 → 프로필 메뉴 기록; 최초 준비 계정의 경로 미확인 | 진입: SOOMGO-T004<br>출발: SOOMGO-T007<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P05](04-evidence.md#page-soomgo-p05) · 직접 근거(일부 속성) · [RAW-008](../SOURCE_INDEX.md#source-raw-008)<br>공백 G08-0939, G08-0940, G08-0941, G08-0942, G08-0943 |
| SOOMGO-P06 | 고수 프로필 · 페이지 | https://soomgo.com/profile | S08 · S5 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=개별 인증·프로필 완료 미확인 / 등록물=기존 대표 보컬 레슨/제공 서비스 / 기타=고수 프로필 관리; 세션별 구분<br>S14 · R05 SOOMGO-P06: 로그인=로그인 / 계정=기존 고수 계정 / 준비=기존 고수 등록·대표 서비스·소개 확인. 준비 항목별 완료와 미완료 시 CRUD 차이 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 고수 홈/프로필 → 제공 서비스·내 소개·경력·상세 설명 진입; R04 별도 기존 프로필은 S11; 서비스·마켓 대상 분리 | 진입: SOOMGO-T007, SOOMGO-T010, SOOMGO-T012<br>출발: SOOMGO-T008, SOOMGO-T011, SOOMGO-T013, SOOMGO-T015, SOOMGO-T017, SOOMGO-T019, SOOMGO-T021, SOOMGO-T032, SOOMGO-T033, SOOMGO-T034<br>폼: 하위 폼 참조 | [SOOMGO-P06](04-evidence.md#page-soomgo-p06) · 직접 근거(일부 속성) · [RAW-009](../SOURCE_INDEX.md#source-raw-009)<br>공백 G08-0944, G08-0945, G08-0946, G08-0947 |
| SOOMGO-P06.1 | 내 소개 편집 · 팝업 | 부모 SOOMGO-P06 · P06 내 소개 편집 | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P06.1: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 내 소개 팝업·연락 시간·직원수·링크; 저장 경로 보고; 기존 지정 고수 프로필; R05 별도 본인 계정 | 진입: SOOMGO-T008, SOOMGO-T009<br>출발: SOOMGO-T009, SOOMGO-T010<br>폼: 일부 필드 정의 | [SOOMGO-P06.1](04-evidence.md#page-soomgo-p06-1) · 일부 확인<br>공백 G08-0948, G08-0949, G08-0950, G08-0951 |
| SOOMGO-P06.2 | 서비스 상세 설명 · 팝업 | 부모 SOOMGO-P06 · P06 서비스 상세 설명 | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P06.2: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 프로필 → 서비스 상세 설명 편집 열기; 동일값 재저장과 신규 서비스 등록 다름 | 진입: SOOMGO-T011<br>출발: SOOMGO-T012<br>폼: 일부 필드 정의 | [SOOMGO-P06.2](04-evidence.md#page-soomgo-p06-2) · 이전 직접 기록(재판독 제한)<br>공백 G08-0952, G08-0953, G08-0954, G08-0955 |
| SOOMGO-P06.3 | 경력 · 영역/편집창 | 부모 SOOMGO-P06 · P06 경력 편집 | S08 · S5 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=개별 인증·프로필 완료 미확인 / 등록물=기존 대표 보컬 레슨/제공 서비스 / 기타=고수 프로필 관리; 세션별 구분<br>S14 · R05 SOOMGO-P06.3: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 경력 편집 영역·기간 입력 표시 기록; 경력 추가·저장 결과 미확인 | 진입: SOOMGO-T013<br>출발: SOOMGO-T014<br>폼: 일부 필드 정의 | [SOOMGO-P06.3](04-evidence.md#page-soomgo-p06-3) · 일부 확인<br>공백 G08-0956, G08-0957, G08-0958, G08-0959 |
| SOOMGO-P06.4 | 활동 지역·범위 · 영역/팝업 | 부모 SOOMGO-P06 · P06 활동 지역·범위 | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드<br>S14 · R05 SOOMGO-P06.4: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | STEP05 16_location_settings_modal.png는 실제 지역 편집 팝업 아님. 위치 참조와 화면 확보 구분.<br>활동 지역·이동 가능 범위 설정 화면 보고; 12/11 상세 편집 미관측; 과거 화면 별도 | 진입: SOOMGO-T015<br>출발: SOOMGO-T016<br>폼: 일부 필드 정의 | [SOOMGO-P06.4](04-evidence.md#page-soomgo-p06-4) · 일부 확인<br>공백 G08-0960, G08-0961, G08-0962, G08-0963, G08-0964 |
| SOOMGO-P06.5 | 포트폴리오 · 영역 후보 | 부모 SOOMGO-P06 · P06 포트폴리오 진입; 별도 주소 미확인 | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드 / S24 별도: 프로필 15%·활동 지역 미등록 안내, 포트폴리오 팝업 (신규 여부 미확인)<br>S14 · R05 SOOMGO-P06.5: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 11/24 포트폴리오 관리 화면 보고/파일 색인; 형태·실제 진입 및 저장 재확인 필요 | 진입: SOOMGO-T017<br>출발: SOOMGO-T018<br>폼: 폼 존재/규격 미확인 | [SOOMGO-P06.5](04-evidence.md#page-soomgo-p06-5) · 직접 근거(일부 속성) · [RAW-009](../SOURCE_INDEX.md#source-raw-009)<br>공백 G08-0965, G08-0966, G08-0967, G08-0968 |
| SOOMGO-P06.6 | 기타 프로필 구역 · 영역 | 부모 SOOMGO-P06 · P06 기타 구역 | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P06.6: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 프로필 기타 구역 관찰 기록; 구체 하위 폼·실제 조건 미확인 | 진입: SOOMGO-T019<br>출발: SOOMGO-T020<br>폼: 폼 존재/규격 미확인 | [SOOMGO-P06.6](04-evidence.md#page-soomgo-p06-6) · 일부 확인<br>공백 G08-0969, G08-0970, G08-0971, G08-0972 |
| SOOMGO-P07 | 제공 서비스 관리 · 페이지 | https://soomgo.com/profile/services | S08 · S5 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=개별 인증·프로필 완료 미확인 / 등록물=기존 대표 보컬 레슨/제공 서비스 / 기타=고수 프로필 관리; 세션별 구분<br>S14 · R05 SOOMGO-P07: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 고수 프로필 → 제공 서비스 → 서비스 추가 진입 보고; 팝업 주소는 R03 대조 확인; 실제 신규 저장 미확인 | 진입: SOOMGO-T021, SOOMGO-T028<br>출발: SOOMGO-T022, SOOMGO-T029, SOOMGO-T030<br>폼: 하위 폼 참조 | [SOOMGO-P07](04-evidence.md#page-soomgo-p07) · 일부 확인<br>공백 G08-0973, G08-0974, G08-0975, G08-0976 |
| SOOMGO-P07.1 | 서비스 추가 · 팝업 | 부모 SOOMGO-P07 · P07 서비스 추가 팝업 | S08 · S3 / R: 로그인=로그인(기존 고수 화면) / 계정=기존 고수 계정 / 준비=서비스 관리 접근; 준비 항목별 완료 미확인 / 등록물=기존 대표 보컬 레슨 및 선택 3/20 / 기타=대표 여부; 선택 3→4→3/20 / S24 별도: 1/20 미디/컴퓨터작곡 레슨 선택; 등록하기 비활성 (신규 여부 미확인)<br>S14 · R05 SOOMGO-P07.1: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | S3 3→4→3/20 선택 원복과 S24 별도 1/20·등록하기 비활성 상태는 별개. 신규 저장 미확인.<br>기존 대표 보컬 레슨 선택된 팝업; 추가 선택·해제 및 등록하기 표시; R03 영상 시작 때 이미 열림; 팝업 열기 동작 자체는 별도 보고 | 진입: SOOMGO-T022<br>출발: SOOMGO-T023<br>폼: 하위 폼 참조 | [SOOMGO-P07.1](04-evidence.md#page-soomgo-p07-1) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007)<br>공백 G08-0977, G08-0978, G08-0979, G08-0980, G08-0981 |
| SOOMGO-P07.1.1 | 검색·선택 상태 · 영역 | 부모 SOOMGO-P07.1 · P07.1 검색·선택 | S08 · S3 / R: 로그인=로그인(기존 고수 화면) / 계정=기존 고수 계정 / 준비=서비스 관리 접근; 준비 항목별 완료 미확인 / 등록물=기존 대표 보컬 레슨 및 선택 3/20 / 기타=대표 여부; 선택 3→4→3/20 / S24 별도: 1/20 미디/컴퓨터작곡 레슨 선택; 등록하기 비활성 (신규 여부 미확인)<br>S14 · R05 SOOMGO-P07.1.1: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 보컬 검색 → 공연/레슨 별도 결과; 3/20 → 4/20 → 3/20; 선택 상태와 실제 등록·해제 저장 구분 | 진입: SOOMGO-T023, SOOMGO-T024, SOOMGO-T025, SOOMGO-T027<br>출발: SOOMGO-T024, SOOMGO-T025, SOOMGO-T026, SOOMGO-T028<br>폼: 일부 필드 정의 | [SOOMGO-P07.1.1](04-evidence.md#page-soomgo-p07-1-1) · 직접 근거(일부 속성) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007)<br>공백 G08-0982, G08-0983, G08-0984, G08-0985 |
| SOOMGO-P07.1.2 | 대표 서비스 해제 차단 안내 · 알림 | 부모 SOOMGO-P07.1 · P07.1 대표 해제 차단 조건 | S08 · S3 / R: 로그인=로그인(기존 고수 화면) / 계정=기존 고수 계정 / 준비=서비스 관리 접근; 준비 항목별 완료 미확인 / 등록물=기존 대표 보컬 레슨 및 선택 3/20 / 기타=대표 여부; 선택 3→4→3/20<br>S14 · R05 SOOMGO-P07.1.2: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | R05 2-2 00:05–00:11 대표 보컬 해제 시도 차단 및 선택 유지; 일반 서비스 제거 결과 미확인.<br>대표 보컬 레슨 해제 시도 → 삭제 불가 안내, 체크 유지; 비대표 삭제·대표 변경 후 삭제 미확인 | 진입: SOOMGO-T026<br>출발: SOOMGO-T027<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P07.1.2](04-evidence.md#page-soomgo-p07-1-2) · 일부 확인<br>공백 G08-0986, G08-0987, G08-0988, G08-0989, G08-0990 |
| SOOMGO-P08 | 서비스별 질문지 · 화면 후보 | 부모 SOOMGO-P07 · P07 서비스별 질문지(11/24) | S08 · S24 / T: 로그인=로그인(보고) / 계정=기존 고수 계정 / 준비=고수 전환·관리 접근; 최초 인증 단계 미확인 / 등록물=기존 고수 프로필 / 기타=고수 모드<br>S14 · R05 SOOMGO-P08: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 미디·컴퓨터작곡 질문지 관측, 다른 분야 조건·동일성 미확인.<br>11/24 레슨 세부 질문지·필터 설정 화면 기록; 별도 페이지/모달 정확 형태·저장 결과 미확인 | 진입: SOOMGO-T030<br>출발: SOOMGO-T031<br>폼: 일부 필드 정의 | [SOOMGO-P08](04-evidence.md#page-soomgo-p08) · 일부 확인<br>공백 G08-0991, G08-0992, G08-0993, G08-0994, G08-0995 |
| SOOMGO-P09 | 공개 프로필 · 페이지 | https://soomgo.com/profile/users/{id}?from=my_info_preview | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P09: 로그인=로그인 / 계정=기존 고수 계정 / 준비=고수 모드 이용 가능. 최초 준비·필수 항목별 완료 및 영향 미확인 / 등록물=기존 대표 서비스 보컬 레슨(목록 확인 사례) | 미확인 / not_established | 로그인 미리보기와 비로그인 공개 조회는 구분.<br>고수 프로필 미리보기 → 공개 프로필 표시; 로그인 세션에서 미리보기; 비로그인 외부 조회 별도 | 진입: SOOMGO-T032<br>출발: 기록 없음<br>폼: 별도 업무 입력 미관측 (없음 확정 아님) | [SOOMGO-P09](04-evidence.md#page-soomgo-p09) · 이전 직접 기록(재판독 제한)<br>공백 G08-0996, G08-0997, G08-0998, G08-0999, G08-1000 |
| SOOMGO-P10 | 마켓 상품 관리 · 별도 범위 | https://soomgo.com/mypage/market/my-products | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P10: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 마켓 상품은 별도 업무, 범위 보류.<br>판매중 상품 목록·가격 표시 보고; 고수 프로필과 개별 마켓 상품 구분, 연동 범위 미확정 | 진입: SOOMGO-T033<br>출발: 기록 없음<br>폼: 별도 범위 미결 | [SOOMGO-P10](04-evidence.md#page-soomgo-p10) · 일부 확인<br>공백 G08-1001, G08-1002, G08-1003, G08-1004, G08-1005 |
| SOOMGO-P11 | 스마트견적 · 별도 범위 | https://soomgo.com/instant-match | S08 · S11 / T: 로그인=로그인(보고) / 계정=기존 지정 고수 계정 / 준비=프로필 관리 접근; 인증·작성 완료 각각 미확인 / 등록물=기존 프로필; 마켓 별도 자원 / 기타=같은 값 재저장; 신규 서비스 아님<br>S14 · R05 SOOMGO-P11: 로그인=미확인 / 계정=미확인 / 준비=미확인 / 등록물=미확인 | 미확인 / not_established | 스마트견적은 별도 업무, 범위 보류.<br>스마트견적 진입 보고, 상세 설정 미관측; 별도 견적 업무, 등록 CRUD 합산 보류 | 진입: SOOMGO-T034<br>출발: 기록 없음<br>폼: 별도 범위 미결 | [SOOMGO-P11](04-evidence.md#page-soomgo-p11) · 일부 확인<br>공백 G08-1006, G08-1007, G08-1008, G08-1009, G08-1010 |

## 2. 공통 동작 정의

기존 동작 ID는 유지한다. 필드 참조는 관련 정의이며 모두 실제 입력/전송되었다는 뜻이 아니다. 행위자·버튼의 정확 selector/좌표가 원본에서 확인되지 않은 경우 새로 추정하지 않는다.

| 동작 ID | 소속 화면 | 목적 | 동작 대상·행동 | 관측/후보 상태 | 조건 | 관련 입력 | 근거 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-A001 | SOOMGO-P01 | 공통 | 계정 메뉴 열기 | 기존 관측·보고 | 기존 고수 로그인 | 기록 없음 | [SOOMGO-A001](04-evidence.md#action-soomgo-a001) · 간접 근거<br>공백 G08-1103, G08-1104 |
| SOOMGO-A002 | SOOMGO-P01.1 | 공통 | 고객 전환 | 기존 관측·보고 | S24 기존 고수 사례 | 기록 없음 | [SOOMGO-A002](04-evidence.md#action-soomgo-a002) · 간접 근거<br>공백 G08-1107, G08-1108 |
| SOOMGO-A003 | SOOMGO-P03 | 공통 | 고객 계정 메뉴 열기 | 이전 화면 (인과 별도) | S24 기존 전환 가능 계정 | 기록 없음 | [SOOMGO-A003](04-evidence.md#action-soomgo-a003) · 이전 직접 기록(재판독 제한)<br>공백 G08-1111, G08-1112 |
| SOOMGO-A004 | SOOMGO-P03.1 | 공통 | 고수 전환 | 기존 관측·보고 | R05/S24 기존 고수 권한 | 기록 없음 | [SOOMGO-A004](04-evidence.md#action-soomgo-a004) · 간접 근거<br>공백 G08-1115, G08-1116 |
| SOOMGO-A005 | SOOMGO-P02 | 공통 | 로그인 및 원래 경로 복귀 | 미확인 | 비로그인/만료 미관측 | 기록 없음 | [SOOMGO-A005](04-evidence.md#action-soomgo-a005) · 미확보<br>공백 G08-1119, G08-1120 |
| SOOMGO-A006 | SOOMGO-P04 | 공통 | 최초 고수 준비/인증 | 미확인 | 신규 계정 미관측 | 기록 없음 | [SOOMGO-A006](04-evidence.md#action-soomgo-a006) · 미확보<br>공백 G08-1123, G08-1124 |
| SOOMGO-A007 | SOOMGO-P05 | 공통/R | 프로필 열기 | 기존 관측·보고 | 기존 고수 모드 | 기록 없음 | [SOOMGO-A007](04-evidence.md#action-soomgo-a007) · 간접 근거<br>공백 G08-1127, G08-1128 |
| SOOMGO-A008 | SOOMGO-P06 | R/U | 내 소개 편집 열기 | 이전 화면 (인과 별도) | S10/S11/R05 별도 기존 고수 | 기록 없음 | [SOOMGO-A008](04-evidence.md#action-soomgo-a008) · 이전 직접 기록(재판독 제한)<br>공백 G08-1131, G08-1132 |
| SOOMGO-A009 | SOOMGO-P06.1 | U | 소개·연락시간 등 편집 | 기존 관측·보고 | S11 같은 값 재입력 | SOOMGO-P06.1-F01, SOOMGO-P06.1-F02, SOOMGO-P06.1-F03, SOOMGO-P06.1-F04, SOOMGO-P06.1-F05, SOOMGO-P06.1-F06, SOOMGO-P06.1-F07, SOOMGO-P06.1-F08, SOOMGO-P06.1-F09, SOOMGO-P06.1-F10, SOOMGO-P06.1-F11 | [SOOMGO-A009](04-evidence.md#action-soomgo-a009) · 간접 근거<br>공백 G08-1135, G08-1136 |
| SOOMGO-A010 | SOOMGO-P06.1 | U | 저장 | 기존 관측·보고 | S10 변경·복구; S11 같은 값 재저장 별도 | SOOMGO-P06.1-F01, SOOMGO-P06.1-F02, SOOMGO-P06.1-F03, SOOMGO-P06.1-F04, SOOMGO-P06.1-F05, SOOMGO-P06.1-F06, SOOMGO-P06.1-F07, SOOMGO-P06.1-F08, SOOMGO-P06.1-F09, SOOMGO-P06.1-F10, SOOMGO-P06.1-F11 | [SOOMGO-A010](04-evidence.md#action-soomgo-a010) · 간접 근거<br>공백 G08-1139, G08-1140 |
| SOOMGO-A011 | SOOMGO-P06 | R/U | 서비스 상세 설명 편집 열기 | 기존 관측·보고 | 기존 지정 고수 | 기록 없음 | [SOOMGO-A011](04-evidence.md#action-soomgo-a011) · 간접 근거<br>공백 G08-1143, G08-1144 |
| SOOMGO-A012 | SOOMGO-P06.2 | U | 상세 설명 입력 후 저장하기 | 기존 관측·보고 | S11 같은 값 저장 | SOOMGO-P06.2-F01 | [SOOMGO-A012](04-evidence.md#action-soomgo-a012) · 간접 근거<br>공백 G08-1147, G08-1148 |
| SOOMGO-A013 | SOOMGO-P06 | R/U | 경력 편집 열기 | 기존 관측·보고 | R05 기존 고수 | 기록 없음 | [SOOMGO-A013](04-evidence.md#action-soomgo-a013) · 간접 근거<br>공백 G08-1151, G08-1152 |
| SOOMGO-A014 | SOOMGO-P06.3 | U | 경력 입력·추가·저장 | 미확인 | 경력 영역만 | SOOMGO-P06.3-F01, SOOMGO-P06.3-F02 | [SOOMGO-A014](04-evidence.md#action-soomgo-a014) · 미확보<br>공백 G08-1155, G08-1156 |
| SOOMGO-A015 | SOOMGO-P06 | R/U | 활동 지역 편집 진입 | 기존 관측·보고 | R05 활동지역 팝업 사례 | 기록 없음 | [SOOMGO-A015](04-evidence.md#action-soomgo-a015) · 간접 근거<br>공백 G08-1159, G08-1160 |
| SOOMGO-A016 | SOOMGO-P06.4 | U | 지역/범위 입력·저장 | 미확인 | 지역·범위 변경 미검증 | SOOMGO-P06.4-F01, SOOMGO-P06.4-F02 | [SOOMGO-A016](04-evidence.md#action-soomgo-a016) · 미확보<br>공백 G08-1163, G08-1164 |
| SOOMGO-A017 | SOOMGO-P06 | R/U | 포트폴리오 관리 열기 | 이전 화면 (인과 별도) | S24 프로필 15%, 별도 사례 | 기록 없음 | [SOOMGO-A017](04-evidence.md#action-soomgo-a017) · 이전 직접 기록(재판독 제한)<br>공백 G08-1167, G08-1168 |
| SOOMGO-A018 | SOOMGO-P06.5 | U | 포트폴리오 입력·저장 | 미확인 | 포트폴리오 폼 미완 | 기록 없음 | [SOOMGO-A018](04-evidence.md#action-soomgo-a018) · 미확보<br>공백 G08-1171, G08-1172 |
| SOOMGO-A019 | SOOMGO-P06 | R/U | 대표 서비스·기타 편집 구역 열기 | 기존 관측·보고 | 기존 고수 | 기록 없음 | [SOOMGO-A019](04-evidence.md#action-soomgo-a019) · 간접 근거<br>공백 G08-1175, G08-1176 |
| SOOMGO-A020 | SOOMGO-P06.6 | U | 대표 서비스 변경/다른 구역 저장 | 미확인 | 기타 프로필 구역 | 기록 없음 | [SOOMGO-A020](04-evidence.md#action-soomgo-a020) · 미확보<br>공백 G08-1179, G08-1180 |
| SOOMGO-A021 | SOOMGO-P06 | C/R/D | 제공 서비스 관리 선택 | 기존 관측·보고 | 기존 고수 | 기록 없음 | [SOOMGO-A021](04-evidence.md#action-soomgo-a021) · 간접 근거<br>공백 G08-1183, G08-1184 |
| SOOMGO-A022 | SOOMGO-P07 | C/D | 서비스 추가 | 기존 관측·보고 | S3/R05 기존 대표 보컬, S24 별도 | 기록 없음 | [SOOMGO-A022](04-evidence.md#action-soomgo-a022) · 간접 근거<br>공백 G08-1187, G08-1188 |
| SOOMGO-A023 | SOOMGO-P07.1 | C/D | 서비스 검색 | 기존 관측·보고 | R05 기존 대표 보컬 3/20 | SOOMGO-P07.1.1-F01 | [SOOMGO-A023](04-evidence.md#action-soomgo-a023) · 간접 근거<br>공백 G08-1191, G08-1192 |
| SOOMGO-A024 | SOOMGO-P07.1.1 | C | 미선택 보컬 공연 선택 | 이전 화면 (인과 별도) | S3 기존 3/20 | SOOMGO-P07.1.1-F02 | [SOOMGO-A024](04-evidence.md#action-soomgo-a024) · 이전 직접 기록(재판독 제한)<br>공백 G08-1195, G08-1196 |
| SOOMGO-A025 | SOOMGO-P07.1.1 | C | 다시 해제 | 이전 화면 (인과 별도) | S3 이번에 선택한 공연 | SOOMGO-P07.1.1-F02 | [SOOMGO-A025](04-evidence.md#action-soomgo-a025) · 이전 직접 기록(재판독 제한)<br>공백 G08-1199, G08-1200 |
| SOOMGO-A026 | SOOMGO-P07.1.1 | D | 대표 서비스 체크 해제 시도 | 이전 화면 (인과 별도) | S3 기존 대표 보컬 | SOOMGO-P07.1.1-F02 | [SOOMGO-A026](04-evidence.md#action-soomgo-a026) · 이전 직접 기록(재판독 제한)<br>공백 G08-1203, G08-1204 |
| SOOMGO-A027 | SOOMGO-P07.1.2 | D | 차단 뒤 체크 상태 확인 | 이전 화면 (인과 별도) | S3 동일 대표 해제 차단 사례 | 기록 없음 | [SOOMGO-A027](04-evidence.md#action-soomgo-a027) · 이전 직접 기록(재판독 제한)<br>공백 G08-1207, G08-1208 |
| SOOMGO-A028 | SOOMGO-P07.1.1 | C/D | 등록하기(신규 선택/일반 해제 조건) | 후보 | 등록하기 활성 관측; 실제 클릭 없음 | SOOMGO-P07.1.1-F02 | [SOOMGO-A028](04-evidence.md#action-soomgo-a028) · 일부 확인<br>공백 G08-1211, G08-1212 |
| SOOMGO-A029 | SOOMGO-P07 | D | 일반 서비스 삭제 아이콘 클릭 | 후보 | S24 휴지통 아이콘 표시 | 기록 없음 | [SOOMGO-A029](04-evidence.md#action-soomgo-a029) · 일부 확인<br>공백 G08-1215, G08-1216 |
| SOOMGO-A030 | SOOMGO-P07 | C/U | 서비스별 질문지 진입 | 기존 관측·보고 | S24 미디·컴퓨터작곡 서비스 | 기록 없음 | [SOOMGO-A030](04-evidence.md#action-soomgo-a030) · 간접 근거<br>공백 G08-1219, G08-1220 |
| SOOMGO-A031 | SOOMGO-P08 | C/U | 프로그램·목적 선택 후 저장 | 미확인 | S24 미디 질문지만 | SOOMGO-P08-F01, SOOMGO-P08-F02 | [SOOMGO-A031](04-evidence.md#action-soomgo-a031) · 미확보<br>공백 G08-1223, G08-1224 |
| SOOMGO-A032 | SOOMGO-P06 | R | 미리보기 | 기존 관측·보고 | 기존 고수 로그인 | 기록 없음 | [SOOMGO-A032](04-evidence.md#action-soomgo-a032) · 간접 근거<br>공백 G08-1227, G08-1228 |
| SOOMGO-A033 | SOOMGO-P06 | R | 마켓 상품 관리 이동 | 별도 범위 | S11 별도 가격 자원 읽기 | 기록 없음 | [SOOMGO-A033](04-evidence.md#action-soomgo-a033) · 미확보<br>공백 G08-1231, G08-1232 |
| SOOMGO-A034 | SOOMGO-P06 | R | 스마트견적 진입 | 별도 범위 | S11 별도 견적 자원 읽기 | 기록 없음 | [SOOMGO-A034](04-evidence.md#action-soomgo-a034) · 미확보<br>공백 G08-1235, G08-1236 |

## 3. 목적별 전이 정의

같은 전이가 여러 목적에 적용되는 경우 목적별 행을 분리하되 ID는 동일하게 참조한다. 업무의 목표 대상은 CRUD 요약의 대상이며, 해당 전이의 실제 대상 상태는 사례 조건에 한정된다. 사용자/플랫폼 행위자 표기는 기존 행동 문구로 명시되는 범위만 기록하며 자동 전이의 원인은 별도 미확인일 수 있다.

### 공통 — 로그인·공통 준비

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T001 | SOOMGO-A001 | SOOMGO-P01 | 기존 고수 로그인 | 계정 메뉴 열기 | SOOMGO-P01.1 · page_or_subscreen · 부모 SOOMGO-P01 · P01 고수 계정 메뉴 | 고수 계정 메뉴 표시 | 기존 관측·보고 / 간접 근거 | 신규/비로그인 조건 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T001](04-evidence.md#transition-soomgo-t001) · 간접 근거<br>공백 G08-1101, G08-1102 |
| SOOMGO-T002 | SOOMGO-A002 | SOOMGO-P01.1 | S24 기존 고수 사례 | 고객 전환 | SOOMGO-P03 · page_or_subscreen · 부모 SOOMGO-P01.1 · P01.1 고객 전환(11/24) | 고객 모드 받은 견적 표시 | 기존 관측·보고 / 간접 근거 | 파일명과 실제 모드 구분; 별도 URL 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T002](04-evidence.md#transition-soomgo-t002) · 간접 근거<br>공백 G08-1105, G08-1106 |
| SOOMGO-T003 | SOOMGO-A003 | SOOMGO-P03 | S24 기존 전환 가능 계정 | 고객 계정 메뉴 열기 | SOOMGO-P03.1 · page_or_subscreen · 부모 SOOMGO-P03 · P03 고객 계정 메뉴 | 고수 전환 메뉴 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 최초 고수 등록과 별개 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T003](04-evidence.md#transition-soomgo-t003) · 이전 직접 기록(재판독 제한)<br>공백 G08-1109, G08-1110 |
| SOOMGO-T004 | SOOMGO-A004 | SOOMGO-P03.1 | R05/S24 기존 고수 권한 | 고수 전환 | SOOMGO-P05 · page_or_subscreen · 부모 SOOMGO-P03.1 · P03.1 고수 전환(11/24) | 고수 메뉴·요청/견적 홈 기록 | 기존 관측·보고 / 간접 근거 | 최초 고수 조건·별도 홈 URL 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T004](04-evidence.md#transition-soomgo-t004) · 간접 근거<br>공백 G08-1113, G08-1114 |
| SOOMGO-T005 | SOOMGO-A005 | SOOMGO-P02 | 비로그인/만료 미관측 | 로그인 및 원래 경로 복귀 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 로그인 화면·복귀 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T005](04-evidence.md#transition-soomgo-t005) · 미확보<br>공백 G08-1117, G08-1118 |
| SOOMGO-T006 | SOOMGO-A006 | SOOMGO-P04 | 신규 계정 미관측 | 최초 고수 준비/인증 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 기존 홈 이미지로 준비 경로 확정 금지 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T006](04-evidence.md#transition-soomgo-t006) · 미확보<br>공백 G08-1121, G08-1122 |
| SOOMGO-T007 | SOOMGO-A007 | SOOMGO-P05 | 기존 고수 모드 | 프로필 열기 | SOOMGO-P06 · page_or_subscreen · https://soomgo.com/profile | 고수 프로필 관리 | 기존 관측·보고 / 간접 근거 | 정확 경로/신규 준비 권한 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T007](04-evidence.md#transition-soomgo-t007) · 간접 근거<br>공백 G08-1125, G08-1126 |

### C — 제공 서비스 연결 추가(프로필 신규 생성 아님)

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T021 | SOOMGO-A021 | SOOMGO-P06 | 기존 고수 | 제공 서비스 관리 선택 | SOOMGO-P07 · page_or_subscreen · https://soomgo.com/profile/services | 제공 서비스 목록 | 기존 관측·보고 / 간접 근거 | 신규 서비스 추가 및 삭제 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T021](04-evidence.md#transition-soomgo-t021) · 간접 근거<br>공백 G08-1181, G08-1182 |
| SOOMGO-T022 | SOOMGO-A022 | SOOMGO-P07 | S3/R05 기존 대표 보컬, S24 별도 | 서비스 추가 | SOOMGO-P07.1 · page_or_subscreen · 부모 SOOMGO-P07 · P07 서비스 추가 팝업 | 선택 팝업 열림 | 기존 관측·보고 / 간접 근거 | 영상 시작 이미 열림 사례와 별도 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T022](04-evidence.md#transition-soomgo-t022) · 간접 근거<br>공백 G08-1185, G08-1186 |
| SOOMGO-T023 | SOOMGO-A023 | SOOMGO-P07.1 | R05 기존 대표 보컬 3/20 | 서비스 검색 | SOOMGO-P07.1.1 · page_or_subscreen · 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 보컬 레슨·보컬 공연 결과 구분 | 기존 관측·보고 / 간접 근거 | 검색 옵션 전체 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T023](04-evidence.md#transition-soomgo-t023) · 간접 근거<br>공백 G08-1189, G08-1190 |
| SOOMGO-T024 | SOOMGO-A024 | SOOMGO-P07.1.1 | S3 기존 3/20 | 미선택 보컬 공연 선택 | SOOMGO-P07.1.1 · same_page_state · 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 4/20 및 등록 버튼 활성 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 실제 연결 저장 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T024](04-evidence.md#transition-soomgo-t024) · 이전 직접 기록(재판독 제한)<br>공백 G08-1193, G08-1194 |
| SOOMGO-T025 | SOOMGO-A025 | SOOMGO-P07.1.1 | S3 이번에 선택한 공연 | 다시 해제 | SOOMGO-P07.1.1 · same_page_state · 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 3/20, 버튼 활성 유지 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 기존 연결 삭제와 다름 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T025](04-evidence.md#transition-soomgo-t025) · 이전 직접 기록(재판독 제한)<br>공백 G08-1197, G08-1198 |
| SOOMGO-T028 | SOOMGO-A028 | SOOMGO-P07.1.1 | 등록하기 활성 관측; 실제 클릭 없음 | 등록하기(신규 선택/일반 해제 조건) | SOOMGO-P07 · page_or_subscreen · https://soomgo.com/profile/services | 제공 서비스 목록 변화 후보 | 후보 / 일부 확인 | 영구 저장·일반 서비스 해제 후 결과 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T028](04-evidence.md#transition-soomgo-t028) · 일부 확인<br>공백 G08-1209, G08-1210 |
| SOOMGO-T030 | SOOMGO-A030 | SOOMGO-P07 | S24 미디·컴퓨터작곡 서비스 | 서비스별 질문지 진입 | SOOMGO-P08 · page_or_subscreen · 부모 SOOMGO-P07 · P07 서비스별 질문지(11/24) | 사용 프로그램·레슨 목적, 저장 비활성 | 기존 관측·보고 / 간접 근거 | 정확 진입 동작/다른 분야 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T030](04-evidence.md#transition-soomgo-t030) · 간접 근거<br>공백 G08-1217, G08-1218 |
| SOOMGO-T031 | SOOMGO-A031 | SOOMGO-P08 | S24 미디 질문지만 | 프로그램·목적 선택 후 저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 선택지/저장 활성·서버 반영 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T031](04-evidence.md#transition-soomgo-t031) · 미확보<br>공백 G08-1221, G08-1222 |

### R — 관리 프로필/공개 프로필, 제공 서비스 조회

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T007 | SOOMGO-A007 | SOOMGO-P05 | 기존 고수 모드 | 프로필 열기 | SOOMGO-P06 · page_or_subscreen · https://soomgo.com/profile | 고수 프로필 관리 | 기존 관측·보고 / 간접 근거 | 정확 경로/신규 준비 권한 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T007](04-evidence.md#transition-soomgo-t007) · 간접 근거<br>공백 G08-1125, G08-1126 |
| SOOMGO-T008 | SOOMGO-A008 | SOOMGO-P06 | S10/S11/R05 별도 기존 고수 | 내 소개 편집 열기 | SOOMGO-P06.1 · page_or_subscreen · 부모 SOOMGO-P06 · P06 내 소개 편집 | 활동명·소개·연락시간·직원수·링크 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 신규/다른 계정 필수 조건 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T008](04-evidence.md#transition-soomgo-t008) · 이전 직접 기록(재판독 제한)<br>공백 G08-1129, G08-1130 |
| SOOMGO-T011 | SOOMGO-A011 | SOOMGO-P06 | 기존 지정 고수 | 서비스 상세 설명 편집 열기 | SOOMGO-P06.2 · page_or_subscreen · 부모 SOOMGO-P06 · P06 서비스 상세 설명 | 상세 설명 입력 | 기존 관측·보고 / 간접 근거 | 카테고리별 차이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T011](04-evidence.md#transition-soomgo-t011) · 간접 근거<br>공백 G08-1141, G08-1142 |
| SOOMGO-T013 | SOOMGO-A013 | SOOMGO-P06 | R05 기존 고수 | 경력 편집 열기 | SOOMGO-P06.3 · page_or_subscreen · 부모 SOOMGO-P06 · P06 경력 편집 | 총 경력 및 추가 버튼 표시 | 기존 관측·보고 / 간접 근거 | 세부 추가 폼 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T013](04-evidence.md#transition-soomgo-t013) · 간접 근거<br>공백 G08-1149, G08-1150 |
| SOOMGO-T015 | SOOMGO-A015 | SOOMGO-P06 | R05 활동지역 팝업 사례 | 활동 지역 편집 진입 | SOOMGO-P06.4 · page_or_subscreen · 부모 SOOMGO-P06 · P06 활동 지역·범위 | 지역·범위 표시 보고 | 기존 관측·보고 / 간접 근거 | R03 S24 잘못 연결 이미지 제외 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T015](04-evidence.md#transition-soomgo-t015) · 간접 근거<br>공백 G08-1157, G08-1158 |
| SOOMGO-T017 | SOOMGO-A017 | SOOMGO-P06 | S24 프로필 15%, 별도 사례 | 포트폴리오 관리 열기 | SOOMGO-P06.5 · page_or_subscreen · 부모 SOOMGO-P06 · P06 포트폴리오 진입; 별도 주소 미확인 | 팝업 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 전체 입력 및 저장 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T017](04-evidence.md#transition-soomgo-t017) · 이전 직접 기록(재판독 제한)<br>공백 G08-1165, G08-1166 |
| SOOMGO-T019 | SOOMGO-A019 | SOOMGO-P06 | 기존 고수 | 대표 서비스·기타 편집 구역 열기 | SOOMGO-P06.6 · page_or_subscreen · 부모 SOOMGO-P06 · P06 기타 구역 | 기타 구역 표시 | 기존 관측·보고 / 간접 근거 | 실제 대표 변경·다른 하위폼 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T019](04-evidence.md#transition-soomgo-t019) · 간접 근거<br>공백 G08-1173, G08-1174 |
| SOOMGO-T021 | SOOMGO-A021 | SOOMGO-P06 | 기존 고수 | 제공 서비스 관리 선택 | SOOMGO-P07 · page_or_subscreen · https://soomgo.com/profile/services | 제공 서비스 목록 | 기존 관측·보고 / 간접 근거 | 신규 서비스 추가 및 삭제 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T021](04-evidence.md#transition-soomgo-t021) · 간접 근거<br>공백 G08-1181, G08-1182 |
| SOOMGO-T032 | SOOMGO-A032 | SOOMGO-P06 | 기존 고수 로그인 | 미리보기 | SOOMGO-P09 · page_or_subscreen · https://soomgo.com/profile/users/{id}?from=my_info_preview | 공개 프로필 모양 및 값 표시 | 기존 관측·보고 / 간접 근거 | 비로그인 공개 접근 및 동일 ID 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T032](04-evidence.md#transition-soomgo-t032) · 간접 근거<br>공백 G08-1225, G08-1226 |
| SOOMGO-T033 | SOOMGO-A033 | SOOMGO-P06 | S11 별도 가격 자원 읽기 | 마켓 상품 관리 이동 | SOOMGO-P10 · page_or_subscreen · https://soomgo.com/mypage/market/my-products | 상품 판매중·가격 표시 | 별도 범위 / 미확보 | 고수 프로필 CRUD 포함 미확정, 별도 경로 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T033](04-evidence.md#transition-soomgo-t033) · 미확보<br>공백 G08-1229, G08-1230 |
| SOOMGO-T034 | SOOMGO-A034 | SOOMGO-P06 | S11 별도 견적 자원 읽기 | 스마트견적 진입 | SOOMGO-P11 · page_or_subscreen · https://soomgo.com/instant-match | 자동 견적 화면 보고 | 별도 범위 / 미확보 | 별도 업무; 상세 폼 및 범위 미정 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T034](04-evidence.md#transition-soomgo-t034) · 미확보<br>공백 G08-1233, G08-1234 |

### U — 기존 고수 프로필 소개/연락시간, 상세 설명

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T008 | SOOMGO-A008 | SOOMGO-P06 | S10/S11/R05 별도 기존 고수 | 내 소개 편집 열기 | SOOMGO-P06.1 · page_or_subscreen · 부모 SOOMGO-P06 · P06 내 소개 편집 | 활동명·소개·연락시간·직원수·링크 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 신규/다른 계정 필수 조건 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T008](04-evidence.md#transition-soomgo-t008) · 이전 직접 기록(재판독 제한)<br>공백 G08-1129, G08-1130 |
| SOOMGO-T009 | SOOMGO-A009 | SOOMGO-P06.1 | S11 같은 값 재입력 | 소개·연락시간 등 편집 | SOOMGO-P06.1 · same_page_state · 부모 SOOMGO-P06 · P06 내 소개 편집 | 저장 버튼 활성 보고 | 기존 관측·보고 / 간접 근거 | 닫기 확인 조건·필수 여부 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T009](04-evidence.md#transition-soomgo-t009) · 간접 근거<br>공백 G08-1133, G08-1134 |
| SOOMGO-T010 | SOOMGO-A010 | SOOMGO-P06.1 | S10 변경·복구; S11 같은 값 재저장 별도 | 저장 | SOOMGO-P06 · page_or_subscreen · https://soomgo.com/profile | 팝업 닫힘 및 값 표시 보고(200) | 기존 관측·보고 / 간접 근거 | 원시 요청·동일 ID/실패 조건 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T010](04-evidence.md#transition-soomgo-t010) · 간접 근거<br>공백 G08-1137, G08-1138 |
| SOOMGO-T011 | SOOMGO-A011 | SOOMGO-P06 | 기존 지정 고수 | 서비스 상세 설명 편집 열기 | SOOMGO-P06.2 · page_or_subscreen · 부모 SOOMGO-P06 · P06 서비스 상세 설명 | 상세 설명 입력 | 기존 관측·보고 / 간접 근거 | 카테고리별 차이 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T011](04-evidence.md#transition-soomgo-t011) · 간접 근거<br>공백 G08-1141, G08-1142 |
| SOOMGO-T012 | SOOMGO-A012 | SOOMGO-P06.2 | S11 같은 값 저장 | 상세 설명 입력 후 저장하기 | SOOMGO-P06 · page_or_subscreen · https://soomgo.com/profile | 프로필 표시값 동일 보고(200) | 기존 관측·보고 / 간접 근거 | 최소 길이 서버 집행·변경값 독립 검증 미완 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T012](04-evidence.md#transition-soomgo-t012) · 간접 근거<br>공백 G08-1145, G08-1146 |
| SOOMGO-T013 | SOOMGO-A013 | SOOMGO-P06 | R05 기존 고수 | 경력 편집 열기 | SOOMGO-P06.3 · page_or_subscreen · 부모 SOOMGO-P06 · P06 경력 편집 | 총 경력 및 추가 버튼 표시 | 기존 관측·보고 / 간접 근거 | 세부 추가 폼 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T013](04-evidence.md#transition-soomgo-t013) · 간접 근거<br>공백 G08-1149, G08-1150 |
| SOOMGO-T014 | SOOMGO-A014 | SOOMGO-P06.3 | 경력 영역만 | 경력 입력·추가·저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 세부 입력·실제 저장 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T014](04-evidence.md#transition-soomgo-t014) · 미확보<br>공백 G08-1153, G08-1154 |
| SOOMGO-T015 | SOOMGO-A015 | SOOMGO-P06 | R05 활동지역 팝업 사례 | 활동 지역 편집 진입 | SOOMGO-P06.4 · page_or_subscreen · 부모 SOOMGO-P06 · P06 활동 지역·범위 | 지역·범위 표시 보고 | 기존 관측·보고 / 간접 근거 | R03 S24 잘못 연결 이미지 제외 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T015](04-evidence.md#transition-soomgo-t015) · 간접 근거<br>공백 G08-1157, G08-1158 |
| SOOMGO-T016 | SOOMGO-A016 | SOOMGO-P06.4 | 지역·범위 변경 미검증 | 지역/범위 입력·저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 실제 변경값 및 저장 결과 부족 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T016](04-evidence.md#transition-soomgo-t016) · 미확보<br>공백 G08-1161, G08-1162 |
| SOOMGO-T017 | SOOMGO-A017 | SOOMGO-P06 | S24 프로필 15%, 별도 사례 | 포트폴리오 관리 열기 | SOOMGO-P06.5 · page_or_subscreen · 부모 SOOMGO-P06 · P06 포트폴리오 진입; 별도 주소 미확인 | 팝업 표시 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 전체 입력 및 저장 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T017](04-evidence.md#transition-soomgo-t017) · 이전 직접 기록(재판독 제한)<br>공백 G08-1165, G08-1166 |
| SOOMGO-T018 | SOOMGO-A018 | SOOMGO-P06.5 | 포트폴리오 폼 미완 | 포트폴리오 입력·저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 전체 필드와 실제 결과 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T018](04-evidence.md#transition-soomgo-t018) · 미확보<br>공백 G08-1169, G08-1170 |
| SOOMGO-T019 | SOOMGO-A019 | SOOMGO-P06 | 기존 고수 | 대표 서비스·기타 편집 구역 열기 | SOOMGO-P06.6 · page_or_subscreen · 부모 SOOMGO-P06 · P06 기타 구역 | 기타 구역 표시 | 기존 관측·보고 / 간접 근거 | 실제 대표 변경·다른 하위폼 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T019](04-evidence.md#transition-soomgo-t019) · 간접 근거<br>공백 G08-1173, G08-1174 |
| SOOMGO-T020 | SOOMGO-A020 | SOOMGO-P06.6 | 기타 프로필 구역 | 대표 서비스 변경/다른 구역 저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 전후 상태/하위폼 및 권한 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T020](04-evidence.md#transition-soomgo-t020) · 미확보<br>공백 G08-1177, G08-1178 |
| SOOMGO-T030 | SOOMGO-A030 | SOOMGO-P07 | S24 미디·컴퓨터작곡 서비스 | 서비스별 질문지 진입 | SOOMGO-P08 · page_or_subscreen · 부모 SOOMGO-P07 · P07 서비스별 질문지(11/24) | 사용 프로그램·레슨 목적, 저장 비활성 | 기존 관측·보고 / 간접 근거 | 정확 진입 동작/다른 분야 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T030](04-evidence.md#transition-soomgo-t030) · 간접 근거<br>공백 G08-1217, G08-1218 |
| SOOMGO-T031 | SOOMGO-A031 | SOOMGO-P08 | S24 미디 질문지만 | 프로그램·목적 선택 후 저장 | 도착 미확인 · unresolved · 미확인 | 미확인 | 미확인 / 미확보 | 선택지/저장 활성·서버 반영 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T031](04-evidence.md#transition-soomgo-t031) · 미확보<br>공백 G08-1221, G08-1222 |

### D — 제공 서비스 연결 제거

| 전이 ID | 동작 ID | 출발 | 대상·상태 및 추가 조건 (사례) | 행동/동작 대상 | 도착 ID/종류/URL | 결과 상태·데이터 변화 | 관측 판정 | 미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-T021 | SOOMGO-A021 | SOOMGO-P06 | 기존 고수 | 제공 서비스 관리 선택 | SOOMGO-P07 · page_or_subscreen · https://soomgo.com/profile/services | 제공 서비스 목록 | 기존 관측·보고 / 간접 근거 | 신규 서비스 추가 및 삭제 결과 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T021](04-evidence.md#transition-soomgo-t021) · 간접 근거<br>공백 G08-1181, G08-1182 |
| SOOMGO-T022 | SOOMGO-A022 | SOOMGO-P07 | S3/R05 기존 대표 보컬, S24 별도 | 서비스 추가 | SOOMGO-P07.1 · page_or_subscreen · 부모 SOOMGO-P07 · P07 서비스 추가 팝업 | 선택 팝업 열림 | 기존 관측·보고 / 간접 근거 | 영상 시작 이미 열림 사례와 별도 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T022](04-evidence.md#transition-soomgo-t022) · 간접 근거<br>공백 G08-1185, G08-1186 |
| SOOMGO-T023 | SOOMGO-A023 | SOOMGO-P07.1 | R05 기존 대표 보컬 3/20 | 서비스 검색 | SOOMGO-P07.1.1 · page_or_subscreen · 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 보컬 레슨·보컬 공연 결과 구분 | 기존 관측·보고 / 간접 근거 | 검색 옵션 전체 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T023](04-evidence.md#transition-soomgo-t023) · 간접 근거<br>공백 G08-1189, G08-1190 |
| SOOMGO-T026 | SOOMGO-A026 | SOOMGO-P07.1.1 | S3 기존 대표 보컬 | 대표 서비스 체크 해제 시도 | SOOMGO-P07.1.2 · page_or_subscreen · 부모 SOOMGO-P07.1 · P07.1 대표 해제 차단 조건 | 삭제 불가 안내·체크 유지 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 일반 서비스/대표 변경 후 삭제 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T026](04-evidence.md#transition-soomgo-t026) · 이전 직접 기록(재판독 제한)<br>공백 G08-1201, G08-1202 |
| SOOMGO-T027 | SOOMGO-A027 | SOOMGO-P07.1.2 | S3 동일 대표 해제 차단 사례 | 차단 뒤 체크 상태 확인 | SOOMGO-P07.1.1 · page_or_subscreen · 부모 SOOMGO-P07.1 · P07.1 검색·선택 | 대표 서비스 선택 유지 | 이전 화면 (인과 별도) / 이전 직접 기록(재판독 제한) | 확인/닫기 정확 동작 미확인 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T027](04-evidence.md#transition-soomgo-t027) · 이전 직접 기록(재판독 제한)<br>공백 G08-1205, G08-1206 |
| SOOMGO-T028 | SOOMGO-A028 | SOOMGO-P07.1.1 | 등록하기 활성 관측; 실제 클릭 없음 | 등록하기(신규 선택/일반 해제 조건) | SOOMGO-P07 · page_or_subscreen · https://soomgo.com/profile/services | 제공 서비스 목록 변화 후보 | 후보 / 일부 확인 | 영구 저장·일반 서비스 해제 후 결과 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T028](04-evidence.md#transition-soomgo-t028) · 일부 확인<br>공백 G08-1209, G08-1210 |
| SOOMGO-T029 | SOOMGO-A029 | SOOMGO-P07 | S24 휴지통 아이콘 표시 | 일반 서비스 삭제 아이콘 클릭 | 도착 미확인 · unresolved · 미확인 | 삭제 화면/결과 미확인 | 후보 / 일부 확인 | 실제 진입 및 저장·대상 부재 미관측 — 기존 관측의 범위 및 원본 제약; 신규 조사 없이 확정 불가 | [SOOMGO-T029](04-evidence.md#transition-soomgo-t029) · 일부 확인<br>공백 G08-1213, G08-1214 |

## 4. CRUD 대상·결과 확인 기준

완료 판단 조건(제안)과 기존 관측 결과는 별개다. 신규 저장, 심사 접수, 공개, 수정, 삭제·취소·중지는 서로 다른 효과로 구분한다.

### SOOMGO-C — 제공 서비스 연결 추가(프로필 신규 생성 아님)

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 제공 서비스 연결 추가(프로필 신규 생성 아님) / S3/R05 기존 고수 본인 대표 보컬; S24 별도 |
| 기존 관측 행동 | 보컬 공연 선택 4/20→다시 해제 3/20; 등록하기 활성(이전 R03 영상 대조) |
| 실제 기존 관측 결과 | 선택 상태 변경만 확인. 등록하기 클릭 및 제공 서비스 연결 유지 미확인 |
| 동일 대상 한계 | 팝업 세션 하나에 대한 선택 상태. 새 영속 자원 식별자 없음 |
| 요청/응답 범위 | NW-SG-01 프로필 읽기 7건 200 요약; 서비스 추가 실제 쓰기 없음 |
| 관련 페이지 | SOOMGO-P06, SOOMGO-P07, SOOMGO-P07.1, SOOMGO-P07.1.1, SOOMGO-P08 |
| 관련 전이 | SOOMGO-T021, SOOMGO-T022, SOOMGO-T023, SOOMGO-T024, SOOMGO-T025, SOOMGO-T028, SOOMGO-T030, SOOMGO-T031 |
| 관련 필드 | SOOMGO-P07.1.1-F01, SOOMGO-P07.1.1-F02, SOOMGO-P08-F01, SOOMGO-P08-F02 |
| 경로 완전성 | 부분 / 전체 미충족 / 미선택 실제 레슨 등록·질문지·연결 재조회, 최초 고수 준비, 일반 서비스와 대표 구분 |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / NW-SG-01 프로필 읽기 7건 200 요약; 서비스 추가 실제 쓰기 없음 |
| 기존 판정 / 세 기준 모두 충족 | 부분 확인 / 아니오 |
| 공백 후보 묶음 | SOOMGO-G01, SOOMGO-G02, SOOMGO-G03, SOOMGO-G04 |
| 업무·결과 요약 근거 | [SOOMGO-C](04-evidence.md#workflow-soomgo-c) · 일부 확인 / [SOOMGO-C](04-evidence.md#crud-result-summary-soomgo-c) · 일부 확인<br>공백 G08-1255, G08-1256 / G08-1257 |

- S3/R05 기존 대표 보컬, 선택 UI: SOOMGO-T021 → SOOMGO-T022 → SOOMGO-T023 → SOOMGO-T024 → SOOMGO-T025 — 3→4→3/20; 저장 미실행
- 실제 연결 저장 후보: SOOMGO-T028 — 영구 추가 미확인
- S24 미디 질문지 별도: SOOMGO-T030 → SOOMGO-T031 — 질문지의 저장 미관측

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-C-RES01 | 제공 서비스 연결 추가 · S3/R05 기존 고수 대표 보컬, 신규 서비스 연결(고수 가입 아님) | SOOMGO-P07, SOOMGO-P07.1, SOOMGO-P07.1.1<br>동작 SOOMGO-A021, SOOMGO-A022, SOOMGO-A023, SOOMGO-A024, SOOMGO-A025, SOOMGO-A028<br>전이 SOOMGO-T021, SOOMGO-T022, SOOMGO-T023, SOOMGO-T024, SOOMGO-T025, SOOMGO-T028<br>관련 필드 SOOMGO-P07.1.1-F01, SOOMGO-P07.1.1-F02 | 대상 계정과 추가 전 미연결 서비스 코드를 식별하고 실제 등록 후 제공 서비스 목록을 다시 열어 신규 연결 유지 확인. | description=3→4→3/20 및 버튼 활성. 실제 등록 클릭 미관측.; support_scope=부분 근거; prior_operation_judgment=부분 확인; case_scope=S3/R05 기존 고수 본인 대표 보컬; S24 별도; identity_limit=팝업 세션 하나에 대한 선택 상태. 새 영속 자원 식별자 없음; request_response_limit=NW-SG-01 프로필 읽기 7건 200 요약; 서비스 추가 실제 쓰기 없음; new_raw_review_this_stage=아니오 | 체크·카운터·버튼 활성은 영구 등록 아님.<br>실제 쓰기·재조회 및 선택 항목 식별/필수 질문지 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-C-RES01](04-evidence.md#result-soomgo-c-res01) · 일부 확인(별도 사례 UI 보완) · [RAW-006](../SOURCE_INDEX.md#source-raw-006), [RAW-007](../SOURCE_INDEX.md#source-raw-007)<br>공백 G08-1237, G08-1238 |
| SOOMGO-C-RES02 | 신규 서비스의 질문지 설정 · S24 미디 레슨 사례, 신규 연결과 별개 | SOOMGO-P08, SOOMGO-P07<br>동작 SOOMGO-A030, SOOMGO-A031<br>전이 SOOMGO-T030, SOOMGO-T031<br>관련 필드 SOOMGO-P08-F01, SOOMGO-P08-F02 | 요청 분야에 대한 질문지 필요 여부와 저장 이후 동일 서비스의 답변 유지 및 연결 상태를 각각 확인할 경로 필요. | description=사용 프로그램·레슨 목적 표시, 저장 비활성. 저장 결과 없음.; support_scope=부분 근거; prior_operation_judgment=부분 확인; case_scope=S3/R05 기존 고수 본인 대표 보컬; S24 별도; identity_limit=팝업 세션 하나에 대한 선택 상태. 새 영속 자원 식별자 없음; request_response_limit=NW-SG-01 프로필 읽기 7건 200 요약; 서비스 추가 실제 쓰기 없음; new_raw_review_this_stage=아니오 | 미디 질문을 모든 분야에 강제하거나 입력 표시를 저장으로 간주 금지.<br>분야별 질문·필수 규칙·저장 결과 및 연결과의 순서 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-C-RES02](04-evidence.md#result-soomgo-c-res02) · 일부 확인<br>공백 G08-1239, G08-1240 |

### SOOMGO-R — 관리 프로필/공개 프로필, 제공 서비스 조회

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 관리 프로필/공개 프로필, 제공 서비스 조회 / S10 지정 고수 랩; S3/R05 대표 보컬 별도 |
| 기존 관측 행동 | 프로필→미리보기 및 제공 서비스 선택 화면 접근 |
| 실제 기존 관측 결과 | S01 관리 프로필 대표 랩, S02/S03 공개 프로필 모양 및 연락 시간, S05 상세 설명 |
| 동일 대상 한계 | 같은 프로필 사진/리뷰/대표 서비스로 한정 연결; 공개 URL의 {id} 원값 재기록 안 함 |
| 요청/응답 범위 | NW-SG-01 프로필 GET 200 요약; 제공 서비스 요청 원본 미확보 |
| 관련 페이지 | SOOMGO-P05, SOOMGO-P06, SOOMGO-P06.1, SOOMGO-P06.2, SOOMGO-P06.3, SOOMGO-P06.4, SOOMGO-P06.5, SOOMGO-P06.6, SOOMGO-P07, SOOMGO-P09 |
| 관련 전이 | SOOMGO-T007, SOOMGO-T008, SOOMGO-T011, SOOMGO-T013, SOOMGO-T015, SOOMGO-T017, SOOMGO-T019, SOOMGO-T021, SOOMGO-T032 |
| 관련 필드 | 기록 없음 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 로그아웃 공개 조회/서비스별 데이터·가격 자원 상세(별도 업무) |
| 입력 완전성 | N/A 후보 또는 입력 미확인 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / NW-SG-01 프로필 GET 200 요약; 제공 서비스 요청 원본 미확보 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | SOOMGO-G01, SOOMGO-G02, SOOMGO-G03, SOOMGO-G06 |
| 업무·결과 요약 근거 | [SOOMGO-R](04-evidence.md#workflow-soomgo-r) · 일부 확인 / [SOOMGO-R](04-evidence.md#crud-result-summary-soomgo-r) · 일부 확인<br>공백 G08-1258, G08-1259 / G08-1260 |

- 기존 고수 프로필/서비스 조회: SOOMGO-T007 → SOOMGO-T021 — 기존 프로필·제공 서비스 표시
- S10/S11 로그인 미리보기: SOOMGO-T032 — 공개 모양/값 확인; 비로그인 공개 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-R-RES01 | 관리 프로필·제공 서비스 조회 · 기존 고수 S10과 S3 별도 | SOOMGO-P06, SOOMGO-P07<br>동작 SOOMGO-A007, SOOMGO-A021<br>전이 SOOMGO-T007, SOOMGO-T021<br>관련 필드 기록 없음 | 같은 고수 계정의 관리 프로필 및 요청 서비스 목록/대표 표시를 식별 확인. | description=S01 대표 랩, S3 대표 보컬 별도; R05 프로필 GET 200 요약.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=S10 지정 고수 랩; S3/R05 대표 보컬 별도; identity_limit=같은 프로필 사진/리뷰/대표 서비스로 한정 연결; 공개 URL의 {id} 원값 재기록 안 함; request_response_limit=NW-SG-01 프로필 GET 200 요약; 제공 서비스 요청 원본 미확보; new_raw_review_this_stage=아니오 | 다른 계정 대표 서비스 또는 팝업 체크 상태로 대체 금지.<br>서비스별 상세, 전체 목록과 원시 GET 미확보. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-R-RES01](04-evidence.md#result-soomgo-r-res01) · 간접 근거<br>공백 G08-1241, G08-1242 |
| SOOMGO-R-RES02 | 공개 미리보기 조회 · S10 기존 고수 로그인 세션 | SOOMGO-P09, SOOMGO-P06<br>동작 SOOMGO-A032<br>전이 SOOMGO-T032<br>관련 필드 기록 없음 | 동일 고수 공개 미리보기에서 요청한 소개·상세 설명·연락시간 확인. 익명 공개 요청이면 별도 접근 조건 확인 필요. | description=S02/S03 미리보기 및 연락시간, S05 상세 설명 기록.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=S10 지정 고수 랩; S3/R05 대표 보컬 별도; identity_limit=같은 프로필 사진/리뷰/대표 서비스로 한정 연결; 공개 URL의 {id} 원값 재기록 안 함; request_response_limit=NW-SG-01 프로필 GET 200 요약; 제공 서비스 요청 원본 미확보; new_raw_review_this_stage=아니오 | 마켓 상품 판매중·가격을 고수 프로필 조회 결과로 혼용 금지.<br>비로그인 공개 접근·동일 식별자 확인 제한. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-R-RES02](04-evidence.md#result-soomgo-r-res02) · 간접 근거<br>공백 G08-1243, G08-1244 |

### SOOMGO-U — 기존 고수 프로필 소개/연락시간, 상세 설명

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 기존 고수 프로필 소개/연락시간, 상세 설명 / S10 값 변경·복구; S11 같은 값 재저장 별도 |
| 기존 관측 행동 | 소개/시간 입력→저장→미리보기→복구 보고; S11 상세 설명 재입력 |
| 실제 기존 관측 결과 | S02 시연 소개와 10:00~22:00, S03 원래 소개와 00:00~00:00; S04/S05 설명 표시(전체 대조 불가) |
| 동일 대상 한계 | S01~S03 사진·리뷰·서비스 일치, 고정 ID 연속/비로그인 조회 미확인 |
| 요청/응답 범위 | 실제 저장 요청/응답 원문 없음. R04 화면 행동 기록, R05 GET은 쓰기 근거 아님 |
| 관련 페이지 | SOOMGO-P06, SOOMGO-P06.1, SOOMGO-P06.2, SOOMGO-P06.3, SOOMGO-P06.4, SOOMGO-P06.5, SOOMGO-P06.6, SOOMGO-P07, SOOMGO-P08, SOOMGO-P09 |
| 관련 전이 | SOOMGO-T008, SOOMGO-T009, SOOMGO-T010, SOOMGO-T011, SOOMGO-T012, SOOMGO-T013, SOOMGO-T014, SOOMGO-T015, SOOMGO-T016, SOOMGO-T017, SOOMGO-T018, SOOMGO-T019, SOOMGO-T020, SOOMGO-T030, SOOMGO-T031 |
| 관련 필드 | SOOMGO-P06.1-F01, SOOMGO-P06.1-F02, SOOMGO-P06.1-F03, SOOMGO-P06.1-F04, SOOMGO-P06.1-F05, SOOMGO-P06.1-F06, SOOMGO-P06.1-F07, SOOMGO-P06.1-F08, SOOMGO-P06.1-F09, SOOMGO-P06.1-F10, SOOMGO-P06.1-F11, SOOMGO-P06.2-F01, SOOMGO-P06.3-F01, SOOMGO-P06.3-F02, SOOMGO-P06.4-F01, SOOMGO-P06.4-F02, SOOMGO-P08-F01, SOOMGO-P08-F02 |
| 경로 완전성 | 한정 결과 기록 / 전체 미충족 / 경력·활동 지역·포트폴리오 등 다른 구역, 동일 ID 재조회, S11 동일값 저장 인과관계 |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 실제 저장 요청/응답 원문 없음. R04 화면 행동 기록, R05 GET은 쓰기 근거 아님 |
| 기존 판정 / 세 기준 모두 충족 | 한정 결과 근거 / 아니오 |
| 공백 후보 묶음 | SOOMGO-G01, SOOMGO-G02, SOOMGO-G03, SOOMGO-G04, SOOMGO-G06 |
| 업무·결과 요약 근거 | [SOOMGO-U](04-evidence.md#workflow-soomgo-u) · 일부 확인 / [SOOMGO-U](04-evidence.md#crud-result-summary-soomgo-u) · 일부 확인<br>공백 G08-1261, G08-1262 / G08-1263 |

- S11 같은 값 재저장 사례: SOOMGO-T008 → SOOMGO-T009 → SOOMGO-T010 → SOOMGO-T011 → SOOMGO-T012 → SOOMGO-T032 — 두 팝업 별도 저장; 실제 값 변경은 S10 별도
- 기타 구역 진입·저장 공백: SOOMGO-T013 → SOOMGO-T014 → SOOMGO-T015 → SOOMGO-T016 → SOOMGO-T017 → SOOMGO-T018 → SOOMGO-T019 → SOOMGO-T020 — 일부 폼/저장 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-U-RES01 | 내 소개·연락 가능 시간 수정 · S10 변경/복구, S11 동일값 재저장 별도 | SOOMGO-P06.1, SOOMGO-P06, SOOMGO-P09<br>동작 SOOMGO-A008, SOOMGO-A009, SOOMGO-A010, SOOMGO-A032<br>전이 SOOMGO-T008, SOOMGO-T009, SOOMGO-T010, SOOMGO-T032<br>관련 필드 SOOMGO-P06.1-F01, SOOMGO-P06.1-F02, SOOMGO-P06.1-F03, SOOMGO-P06.1-F04, SOOMGO-P06.1-F05, SOOMGO-P06.1-F06, SOOMGO-P06.1-F07, SOOMGO-P06.1-F08, SOOMGO-P06.1-F09, SOOMGO-P06.1-F10, SOOMGO-P06.1-F11 | 같은 고수의 변경 전후 요청값과 관리 프로필, 재열기 및 공개 미리보기 비교. | description=S02 10:00~22:00 및 시연 소개, S03 00:00~00:00 및 원래 소개. S11 동일값 PUT 200 보고.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=S10 값 변경·복구; S11 같은 값 재저장 별도; identity_limit=S01~S03 사진·리뷰·서비스 일치, 고정 ID 연속/비로그인 조회 미확인; request_response_limit=실제 저장 요청/응답 원문 없음. R04 화면 행동 기록, R05 GET은 쓰기 근거 아님; new_raw_review_this_stage=아니오 | 동일값 재저장만으로 변경 반영 인과관계 단정 금지.<br>고정 ID·원시 저장 응답 및 로그아웃 공개 확인 부족. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-U-RES01](04-evidence.md#result-soomgo-u-res01) · 간접 근거<br>공백 G08-1245, G08-1246 |
| SOOMGO-U-RES02 | 서비스 상세 설명 수정 · S10/S11 기존 프로필의 설명 구역 | SOOMGO-P06.2, SOOMGO-P06, SOOMGO-P09<br>동작 SOOMGO-A011, SOOMGO-A012, SOOMGO-A032<br>전이 SOOMGO-T011, SOOMGO-T012, SOOMGO-T032<br>관련 필드 SOOMGO-P06.2-F01 | 요청한 설명 전체를 같은 프로필의 재열기 및 미리보기에서 대조. 일부 스크롤 화면만으로 전체 일치 단정 금지. | description=S04/S05 설명 표시, S11 같은 값 저장 200 보고.; support_scope=한정 결과 기록; prior_operation_judgment=한정 결과 근거; case_scope=S10 값 변경·복구; S11 같은 값 재저장 별도; identity_limit=S01~S03 사진·리뷰·서비스 일치, 고정 ID 연속/비로그인 조회 미확인; request_response_limit=실제 저장 요청/응답 원문 없음. R04 화면 행동 기록, R05 GET은 쓰기 근거 아님; new_raw_review_this_stage=아니오 | 일부 표시나 200만으로 전체 변경값 확인 불가.<br>전체 문자열 재조회 및 원시 요청·응답 제한. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-U-RES02](04-evidence.md#result-soomgo-u-res02) · 간접 근거<br>공백 G08-1247, G08-1248 |
| SOOMGO-U-RES03 | 그 외 프로필·질문지 수정 · 경력, 활동 지역, 포트폴리오, 기타 구역 및 서비스별 질문지 | SOOMGO-P06.3, SOOMGO-P06.4, SOOMGO-P06.5, SOOMGO-P06.6, SOOMGO-P08<br>동작 SOOMGO-A014, SOOMGO-A016, SOOMGO-A018, SOOMGO-A020, SOOMGO-A031<br>전이 SOOMGO-T014, SOOMGO-T016, SOOMGO-T018, SOOMGO-T020, SOOMGO-T031<br>관련 필드 SOOMGO-P06.3-F01, SOOMGO-P06.3-F02, SOOMGO-P06.4-F01, SOOMGO-P06.4-F02, SOOMGO-P08-F01, SOOMGO-P08-F02 | 요청 구역별 수정 대상과 저장 단위 구분 후 동일 자원의 변경값 재조회 방법 확인 필요. | description=편집 영역·추가 버튼·미디 질문 일부 관측; 실제 저장 미확인.; support_scope=부분 근거; prior_operation_judgment=한정 결과 근거; case_scope=S10 값 변경·복구; S11 같은 값 재저장 별도; identity_limit=S01~S03 사진·리뷰·서비스 일치, 고정 ID 연속/비로그인 조회 미확인; request_response_limit=실제 저장 요청/응답 원문 없음. R04 화면 행동 기록, R05 GET은 쓰기 근거 아님; new_raw_review_this_stage=아니오 | 소개·상세 설명 저장 성공을 다른 구역에 일반화 금지.<br>하위 전체 폼·저장·결과 미확보. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-U-RES03](04-evidence.md#result-soomgo-u-res03) · 직접 근거(일부 속성) · [RAW-009](../SOURCE_INDEX.md#source-raw-009)<br>공백 G08-1249, G08-1250 |

### SOOMGO-D — 제공 서비스 연결 제거

| 항목 | 정의/판정 |
| --- | --- |
| 대상 및 사례 | 제공 서비스 연결 제거 / S3 기존 대표 보컬 레슨 |
| 기존 관측 행동 | 대표 체크 해제 시도 |
| 실제 기존 관측 결과 | 대표 서비스 삭제 불가 안내, 체크 유지·등록하기 회색(이전 R03 직접 대조). 신규 선택 취소는 기존 연결 삭제 아님 |
| 동일 대상 한계 | 대표 서비스 대상 확인; 일반 서비스 실제 삭제 대상 없음 |
| 요청/응답 범위 | 서버 호출/응답 미확인; 프로필 GET은 삭제 근거 아님 |
| 관련 페이지 | SOOMGO-P06, SOOMGO-P07, SOOMGO-P07.1, SOOMGO-P07.1.1, SOOMGO-P07.1.2 |
| 관련 전이 | SOOMGO-T021, SOOMGO-T022, SOOMGO-T023, SOOMGO-T026, SOOMGO-T027, SOOMGO-T028, SOOMGO-T029 |
| 관련 필드 | SOOMGO-P07.1.1-F01, SOOMGO-P07.1.1-F02 |
| 경로 완전성 | 부분 / 전체 미충족 / 대표 변경 후 일반 서비스 제거/저장/부재, 프로필 자체 삭제와 구분 |
| 입력 완전성 | 부분 / 업무 관련 전체 폼 및 개별/복합 조건 미입증; 확인/검색/필터·대표 분기도 N/A 확정하지 않음 |
| 근거 완전성 | 일부 / 독립 검증 충분성 미충족 / 서버 호출/응답 미확인; 프로필 GET은 삭제 근거 아님 |
| 기존 판정 / 세 기준 모두 충족 | 부분 확인 / 아니오 |
| 공백 후보 묶음 | SOOMGO-G01, SOOMGO-G02, SOOMGO-G03, SOOMGO-G05 |
| 업무·결과 요약 근거 | [SOOMGO-D](04-evidence.md#workflow-soomgo-d) · 일부 확인 / [SOOMGO-D](04-evidence.md#crud-result-summary-soomgo-d) · 일부 확인<br>공백 G08-1264, G08-1265 / G08-1266 |

- S3 대표 해제 차단: SOOMGO-T022 → SOOMGO-T023 → SOOMGO-T026 → SOOMGO-T027 — 실패/차단, 삭제 성공 아님
- 일반 서비스 제거 후보: SOOMGO-T028 → SOOMGO-T029 — 실제 해제·저장·재조회 미확인

| 결과 ID | 목표/대상 범위 | 확인 위치·동작·전이 | 성공 판단 조건 (제안) | 기존 관측 및 지지 범위 | 성공 아님/미확인 | 근거 및 공백 |
| --- | --- | --- | --- | --- | --- | --- |
| SOOMGO-D-RES01 | 일반 제공 서비스 연결 제거 · 대표가 아닌 일반 서비스; 프로필 삭제 제외 | SOOMGO-P07, SOOMGO-P07.1, SOOMGO-P07.1.1<br>동작 SOOMGO-A028, SOOMGO-A029<br>전이 SOOMGO-T028, SOOMGO-T029<br>관련 필드 SOOMGO-P07.1.1-F02 | 동일 계정의 기존 일반 서비스 연결을 특정한 뒤 실제 제거/저장 및 제공 서비스 목록 재조회에서 부재 확인. | description=일반 서비스 제거 결과 없음; 추가 선택 원복은 기존 연결 삭제 아님.; support_scope=미관측; prior_operation_judgment=부분 확인; case_scope=S3 기존 대표 보컬 레슨; identity_limit=대표 서비스 대상 확인; 일반 서비스 실제 삭제 대상 없음; request_response_limit=서버 호출/응답 미확인; 프로필 GET은 삭제 근거 아님; new_raw_review_this_stage=아니오 | 미선택 항목을 선택했다 되돌린 것은 삭제 아님.<br>실제 일반 서비스 삭제 실행·서버 결과·재조회 없음. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-D-RES01](04-evidence.md#result-soomgo-d-res01) · 미확보<br>공백 G08-1251, G08-1252 |
| SOOMGO-D-RES02 | 대표 서비스 해제 차단 확인 · S3 기존 대표 보컬에 한정한 실패/제약 분기 | SOOMGO-P07.1.1, SOOMGO-P07.1.2<br>동작 SOOMGO-A026, SOOMGO-A027<br>전이 SOOMGO-T026, SOOMGO-T027<br>관련 필드 SOOMGO-P07.1.1-F02 | 대표 서비스 해제 요청에 차단 안내가 나타나고 기존 선택이 유지되는지 확인. 이 경우 삭제 성공이 아닌 차단 결과로 기록. | description=대표 보컬 해제 차단 안내 및 체크 유지 이전 직접 관측.; support_scope=차단 관측; prior_operation_judgment=부분 확인; case_scope=S3 기존 대표 보컬 레슨; identity_limit=대표 서비스 대상 확인; 일반 서비스 실제 삭제 대상 없음; request_response_limit=서버 호출/응답 미확인; 프로필 GET은 삭제 근거 아님; new_raw_review_this_stage=아니오 | 차단은 해당 사례의 실패 결과이며 모든 서비스 삭제 미지원 아님.<br>다른 대표 서비스·계정 및 실제 영구 상태/서버 차단 원문 미확인. — 기존 관측 조건과 원본/실행 범위의 한계. 신규 조사 없이 확정하지 않음. | [SOOMGO-D-RES02](04-evidence.md#result-soomgo-d-res02) · 이전 직접 기록(재판독 제한)<br>공백 G08-1253, G08-1254 |

