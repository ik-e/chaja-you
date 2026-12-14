# 숨고 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](soomgo.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json).

제공 서비스 연결 C/D, 프로필 U/R, 마켓·견적 별도 대상. 하나의 상품 CRUD로 확정하지 않음.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
SOOMGO_P01["P01 대표 홈<br/>https://soomgo.com/ (보고의 대표 주소)<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P01_1["P01.1 고수 계정 메뉴<br/>부모 P01<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
SOOMGO_P03["P03 고객 모드 홈<br/>미확인<br/>관측: 로그인"]
SOOMGO_P03_1["P03.1 고객 계정 메뉴<br/>부모 P03<br/>관측: 로그인"]
SOOMGO_P04["P04 최초 고수 준비 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
SOOMGO_P05["P05 고수 요청·견적 홈<br/>https://soomgo.com/requests/received (보고)<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P06["P06 고수 프로필<br/>https://soomgo.com/profile<br/>관측: 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
SOOMGO_P06_1["P06.1 내 소개 편집<br/>부모 P06<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P06_2["P06.2 서비스 상세 설명<br/>부모 P06<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P06_3["P06.3 경력<br/>부모 P06<br/>관측: 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
SOOMGO_P06_4["P06.4 활동 지역·범위<br/>부모 P06<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P06_5["P06.5 포트폴리오<br/>미확인<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P06_6["P06.6 기타 프로필 구역<br/>부모 P06<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P07["P07 제공 서비스 관리<br/>https://soomgo.com/profile/services<br/>관측: 로그인(보고) / 기존 대표 보컬 레슨/제공 서비스"]
SOOMGO_P07_1["P07.1 서비스 추가<br/>https://soomgo.com/profile/services (부모)<br/>관측: 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
SOOMGO_P07_1_1["P07.1.1 검색·선택 상태<br/>부모 P07.1<br/>관측: 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
SOOMGO_P07_1_2["P07.1.2 대표 서비스 해제 차단 안내<br/>부모 P07.1<br/>관측: 로그인(기존 고수 화면) / 기존 대표 보컬 레슨 및 선택 3/20"]
SOOMGO_P08["P08 서비스별 질문지<br/>미확인<br/>관측: 로그인(보고) / 기존 고수 프로필"]
SOOMGO_P09["P09 공개 프로필<br/>https://soomgo.com/profile/users/{id}?from=my_info_preview (보고)<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P10["P10 마켓 상품 관리<br/>https://soomgo.com/mypage/market/my-products<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P11["P11 스마트견적<br/>https://soomgo.com/instant-match<br/>관측: 로그인(보고) / 기존 프로필; 마켓 별도 자원"]
SOOMGO_P01 -.->|"공통 · 계정<br/>기존 고수<br/>계정 메뉴 표시"| SOOMGO_P01_1
SOOMGO_P03 -.->|"공통 · 계정<br/>기존 고객 모드<br/>계정 메뉴 열기"| SOOMGO_P03_1
SOOMGO_P03_1 -.->|"공통 · 기존 고수 전환<br/>기존 계정<br/>고수 모드 전환"| SOOMGO_P05
SOOMGO_P05 -.->|"공통 · 고수 프로필<br/>기존 고수<br/>프로필 선택"| SOOMGO_P06
SOOMGO_P06 -.->|"R/C/D · 제공 서비스 연결<br/>기존 고수<br/>제공 서비스 선택"| SOOMGO_P07
SOOMGO_P07 -.->|"C · 새 서비스 연결<br/>기존 고수<br/>서비스 추가"| SOOMGO_P07_1
SOOMGO_P07_1 -.->|"C · 미연결 서비스<br/>S5 기존 대표 보컬 포함<br/>검색 및 미선택 서비스 체크"| SOOMGO_P07_1_1
SOOMGO_P07_1_1 -->|"D · 대표 보컬 서비스<br/>S5 기존 대표 서비스<br/>대표 체크 해제 시도"| SOOMGO_P07_1_2
SOOMGO_P06 -.->|"U/R · 고수 프로필 소개<br/>기존 고수<br/>내 소개 편집"| SOOMGO_P06_1
SOOMGO_P06_1 -.->|"U · 고수 소개<br/>S01/S02/S03 기존 값<br/>소개·연락시간 등 입력 후 저장"| SOOMGO_P06
SOOMGO_P06 -.->|"U/R · 서비스 상세 설명<br/>기존 프로필<br/>서비스 상세 설명 편집"| SOOMGO_P06_2
SOOMGO_P06_2 -.->|"U · 서비스 상세 설명<br/>S04/S05 기존 값<br/>입력 후 저장하기"| SOOMGO_P06
SOOMGO_P06 -.->|"U/R · 경력<br/>기존 프로필<br/>경력 편집 접근"| SOOMGO_P06_3
SOOMGO_P06 -.->|"U/R · 활동 지역·범위<br/>기존 프로필<br/>지역·범위 접근"| SOOMGO_P06_4
SOOMGO_P06 -.->|"R · 고수 프로필<br/>기존 고수<br/>미리보기"| SOOMGO_P09
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| SOOMGO-P01 · 대표 홈 | 페이지 | https://soomgo.com/ (보고의 대표 주소) [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 | △ — 고수 GNB/계정 메뉴 기존 보고, 최초 진입 미확인 · [R03 SOOMGO-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01) |
| SOOMGO-P01.1 · 고수 계정 메뉴 | 메뉴 / SOOMGO-P01 | 부모 P01 [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 | △ — 고객 전환 기존 보고, 연속 원본 미재생 · [R03 SOOMGO-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01-1) |
| SOOMGO-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 로그인 및 원래 경로 복귀 미확인 · [R03 SOOMGO-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p02) |
| SOOMGO-P03 · 고객 모드 홈 | 페이지 | 미확인 [X] | 로그인: 로그인; 계정: 기존 계정(고수 전환 가능); 준비: 최초 고수 준비 상태 미확인; 등록물: 고객 받은 견적 표시; 레슨 등록물 미확인; 기타: 고객 모드·고수전환 메뉴 | △ — STEP02 고객 화면 확인, 고수 전환 결과 보고 · [R03 SOOMGO-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03) |
| SOOMGO-P03.1 · 고객 계정 메뉴 | 메뉴 / SOOMGO-P03 | 부모 P03 [△] | 로그인: 로그인; 계정: 기존 계정(고수 전환 가능); 준비: 최초 고수 준비 상태 미확인; 등록물: 고객 받은 견적 표시; 레슨 등록물 미확인; 기타: 고객 모드·고수전환 메뉴 | △ — 고수 전환 버튼 확인, 기존 모드 전환과 최초 고수 등록 구분 · [R03 SOOMGO-P03.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03-1) |
| SOOMGO-P04 · 최초 고수 준비 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 최초 준비→업무 진입 미확인 · [R03 SOOMGO-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p04) |
| SOOMGO-P05 · 고수 요청·견적 홈 | 페이지 | https://soomgo.com/requests/received (보고) [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 | △ — 고수 요청·견적 홈→프로필 기록 · [R03 SOOMGO-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p05) |
| SOOMGO-P06 · 고수 프로필 | 페이지 | https://soomgo.com/profile [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 개별 인증·프로필 완료 미확인; 등록물: 기존 대표 보컬 레슨/제공 서비스; 기타: 고수 프로필 관리; 세션별 구분 | △ — S01 프로필·미리보기/제공 서비스; U/R 결과 일부, C/D 연결 영속 미확인 · [R03 SOOMGO-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) |
| SOOMGO-P06.1 · 내 소개 편집 | 팝업 / SOOMGO-P06 | 부모 P06 [△] / 기존 보고: 상위 프로필 URL | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | △ — S01/S02/S03 소개·연락시간 전후, 저장 동작 보고 · [R03 SOOMGO-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-1) |
| SOOMGO-P06.2 · 서비스 상세 설명 | 팝업 / SOOMGO-P06 | 부모 P06 [△] / 기존 보고: 상위 프로필 URL | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | △ — S04 입력·S05 공개 설명 표시, 같은값 저장 및 전체 일치 미확인 · [R03 SOOMGO-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-2) |
| SOOMGO-P06.3 · 경력 | 영역/편집창 / SOOMGO-P06 | 부모 P06 [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 개별 인증·프로필 완료 미확인; 등록물: 기존 대표 보컬 레슨/제공 서비스; 기타: 고수 프로필 관리; 세션별 구분 | △ — 경력 편집 접근 보고, 저장·재조회 미확인 · [R03 SOOMGO-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-3) |
| SOOMGO-P06.4 · 활동 지역·범위 | 영역/팝업 / SOOMGO-P06 | 부모 P06 [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 | △ — 지역·범위 진입 기록, 변경 저장 미확인 · [R03 SOOMGO-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-4) |
| SOOMGO-P06.5 · 포트폴리오 | 영역 후보 / SOOMGO-P06 | 미확인 [X] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 / S24 별도: 프로필 15%·활동 지역 미등록 안내, 포트폴리오 팝업 (신규 여부 미확인) | △ — 포트폴리오 화면 보고, 저장 미확인 · [R03 SOOMGO-P06.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-5) |
| SOOMGO-P06.6 · 기타 프로필 구역 | 영역 / SOOMGO-P06 | 부모 P06 [△] | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | △ — 기타 구역 관측, 개별 저장·재조회 미확인 · [R03 SOOMGO-P06.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-6) |
| SOOMGO-P07 · 제공 서비스 관리 | 페이지 | https://soomgo.com/profile/services [△] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 개별 인증·프로필 완료 미확인; 등록물: 기존 대표 보컬 레슨/제공 서비스; 기타: 고수 프로필 관리; 세션별 구분 | △ — 제공 서비스→팝업 보고 및 선택 상태 확인, 실제 등록/해제 저장 미확인 · [R03 SOOMGO-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) |
| SOOMGO-P07.1 · 서비스 추가 | 팝업 / SOOMGO-P07 | https://soomgo.com/profile/services (부모) [O] | 로그인: 로그인(기존 고수 화면); 계정: 기존 고수 계정; 준비: 서비스 관리 접근; 준비 항목별 완료 미확인; 등록물: 기존 대표 보컬 레슨 및 선택 3/20; 기타: 대표 여부; 선택 3→4→3/20 / S24 별도: 1/20 미디/컴퓨터작곡 레슨 선택; 등록하기 비활성 (신규 여부 미확인) | △ — R03 이전 3→4→3 선택; 등록하기 클릭 없음 · [R03 SOOMGO-P07.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1) |
| SOOMGO-P07.1.1 · 검색·선택 상태 | 영역 / SOOMGO-P07.1 | 부모 P07.1 [O] / 기존 보고: https://soomgo.com/profile/services | 로그인: 로그인(기존 고수 화면); 계정: 기존 고수 계정; 준비: 서비스 관리 접근; 준비 항목별 완료 미확인; 등록물: 기존 대표 보컬 레슨 및 선택 3/20; 기타: 대표 여부; 선택 3→4→3/20 / S24 별도: 1/20 미디/컴퓨터작곡 레슨 선택; 등록하기 비활성 (신규 여부 미확인) | △ — 선택·검색 조건 확인, 상위 P07 저장 참조 · [R03 SOOMGO-P07.1.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) |
| SOOMGO-P07.1.2 · 대표 서비스 해제 차단 안내 | 알림 / SOOMGO-P07.1 | 부모 P07.1 [O] | 로그인: 로그인(기존 고수 화면); 계정: 기존 고수 계정; 준비: 서비스 관리 접근; 준비 항목별 완료 미확인; 등록물: 기존 대표 보컬 레슨 및 선택 3/20; 기타: 대표 여부; 선택 3→4→3/20 | O — R03 이전 직접 대조 대표 체크 해제→차단 안내·체크 유지(00:07~00:07.5); 해당 차단 분기만 O · [R03 SOOMGO-P07.1.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-2) |
| SOOMGO-P08 · 서비스별 질문지 | 화면 후보 | 미확인 [X] | 로그인: 로그인(보고); 계정: 기존 고수 계정; 준비: 고수 전환·관리 접근; 최초 인증 단계 미확인; 등록물: 기존 고수 프로필; 기타: 고수 모드 | △ — 질문지 화면 기존 기록; 저장·재조회 미확인 · [R03 SOOMGO-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p08) |
| SOOMGO-P09 · 공개 프로필 | 페이지 | https://soomgo.com/profile/users/{id}?from=my_info_preview (보고) [△] / 기존 보고: https://soomgo.com/profile/users/{id}?from=my_info_preview | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | △ — S02/S03/S05 공개 모양 확인; 신규 연결 및 비로그인 조회 미확인 · [R03 SOOMGO-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p09) |
| SOOMGO-P10 · 마켓 상품 관리 | 별도 범위 | https://soomgo.com/mypage/market/my-products [△] | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | — — 마켓 상품 별도 대상, 범위 미확정. 가격 표시 기록 유지 · [R03 SOOMGO-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p10) |
| SOOMGO-P11 · 스마트견적 | 별도 범위 | https://soomgo.com/instant-match [△] | 로그인: 로그인(보고); 계정: 기존 지정 고수 계정; 준비: 프로필 관리 접근; 인증·작성 완료 각각 미확인; 등록물: 기존 프로필; 마켓 별도 자원; 기타: 같은 값 재저장; 신규 서비스 아님 | — — 스마트견적 별도 대상, 범위 미확정. 진입 기록 유지 · [R03 SOOMGO-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p11) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | SOOMGO-P01 | 기존 고수 | 사용자 · 계정 메뉴 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P01.1 · 고수/고객 전환 메뉴 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 계정 | SOOMGO-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 계정 | SOOMGO-P03 | 기존 고객 모드 | 사용자 · 계정 메뉴 열기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P03.1 · 고수 전환 버튼 표시 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 기존 고수 전환 | SOOMGO-P03.1 | 기존 계정 | 사용자 · 고수 모드 전환 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P05 · 요청·견적 홈 표시 보고; 최초 고수 준비 아님 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 최초 고수 | SOOMGO-P04 | 신규 계정 | 미확인(사용자 또는 플랫폼) · 최초 고수 준비 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 전체 절차 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 고수 프로필 | SOOMGO-P05 | 기존 고수 | 사용자 · 프로필 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06 · 관리 화면 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 제공 서비스 연결 | SOOMGO-P06 | 기존 고수 | 사용자 · 제공 서비스 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07 · 관리 화면; 등록/해제 저장 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 새 서비스 연결 | SOOMGO-P07 | 기존 고수 | 사용자 · 서비스 추가 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07.1 · 검색·선택 팝업 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 미연결 서비스 | SOOMGO-P07.1 | S5 기존 대표 보컬 포함 | 사용자 · 검색 및 미선택 서비스 체크 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07.1.1 · 3/20→4/20, 등록 버튼 활성; 저장하지 않음 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 방금 선택한 서비스 | SOOMGO-P07.1.1 | S5 4/20 | 사용자 · 선택 해제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07.1.1 · 3/20, 등록 버튼 활성 유지; 저장 별개 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 새 서비스 연결 | SOOMGO-P07.1.1 | 미선택 항목 선택 후 | 사용자 · 등록하기 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 등록 및 동일 목록 재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 서비스별 질문지 | SOOMGO-P08 | 서비스별 조건 미확인 | 미확인(사용자 또는 플랫폼) · 질문지 입력·저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 전체 폼·결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 제공 서비스 연결 | SOOMGO-P06 | 기존 고수 | 사용자 · 제공 서비스 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07 · 관리 화면; 등록/해제 저장 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 고수 프로필 소개 | SOOMGO-P06 | 기존 고수 | 사용자 · 내 소개 편집 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.1 · 편집 팝업 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 서비스 상세 설명 | SOOMGO-P06 | 기존 프로필 | 사용자 · 서비스 상세 설명 편집 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.2 · 입력 팝업 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 경력 | SOOMGO-P06 | 기존 프로필 | 사용자 · 경력 편집 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.3 · 저장·재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-3) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 활동 지역·범위 | SOOMGO-P06 | 기존 프로필 | 사용자 · 지역·범위 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.4 · 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-4) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 고수 프로필 | SOOMGO-P06 | 기존 고수 | 사용자 · 미리보기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P09 · 공개 모양 및 값 표시; 비로그인 접근 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p09) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 마켓 상품(별도 범위) | SOOMGO-P10 | 기존 고수 | 사용자 · 관리 화면 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 판매 상태 및 가격 표시 기록; 제공 서비스 연결과 별개 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p10) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 스마트견적(별도 범위) | SOOMGO-P11 | 기존 고수 | 사용자 · 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 별도 대상 범위 미확정 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p11) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 고수 프로필 소개 | SOOMGO-P06 | 기존 고수 | 사용자 · 내 소개 편집 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.1 · 편집 팝업 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 고수 소개 | SOOMGO-P06.1 | S01/S02/S03 기존 값 | 사용자 · 소개·연락시간 등 입력 후 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06 · 같은 값 저장 200 보고; 전체 변경 인과 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 서비스 상세 설명 | SOOMGO-P06 | 기존 프로필 | 사용자 · 서비스 상세 설명 편집 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.2 · 입력 팝업 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 서비스 상세 설명 | SOOMGO-P06.2 | S04/S05 기존 값 | 사용자 · 입력 후 저장하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06 · 200 및 공개 설명 표시 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 경력 | SOOMGO-P06 | 기존 프로필 | 사용자 · 경력 편집 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.3 · 저장·재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-3) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 활동 지역·범위 | SOOMGO-P06 | 기존 프로필 | 사용자 · 지역·범위 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P06.4 · 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-4) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 서비스별 질문지 | SOOMGO-P08 | 서비스별 조건 미확인 | 미확인(사용자 또는 플랫폼) · 질문지 입력·저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 전체 폼·결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 제공 서비스 연결 | SOOMGO-P06 | 기존 고수 | 사용자 · 제공 서비스 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07 · 관리 화면; 등록/해제 저장 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 대표 보컬 서비스 | SOOMGO-P07.1.1 | S5 기존 대표 서비스 | 사용자 · 대표 체크 해제 시도 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | SOOMGO-P07.1.2 · 삭제 불가 안내, 체크/3/20 유지(R03 원본 00:07–00:07.5) | 관측 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| 일반 제공 서비스 | SOOMGO-P07 | S24 기존 고수 | 사용자 · 휴지통/해제 동작 후보 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 제거·저장·재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 제공 서비스 추가 후보(레슨 상품 범위 합의 전) | R05 3/20→4/20 선택 상태; 등록 클릭·저장 미관측 | 요청 항목 추가 후 동일 계정 제공 서비스 목록 재조회 | {"경로":"부분","입력":"부분","근거":"부분","남은공백":"서비스 선택까지만; 요청 대상 정의와 신규 저장 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 프로필 수정이나 마켓 상품 등록과 구별; 신규 추가 결과 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| U · 고수 프로필 내 소개·서비스 상세 설명 | R04 12/11 같은 값 저장 2건 200 및 공개/편집 값 일치; 12/10 변경 후 복원 별도 | 요청 변경값의 관리/공개 재조회 일치 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"일부 프로필 저장, 나머지 폼 및 계정-서비스 범위 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 일부 프로필 구역만; 전체 폼 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| D · 제공 서비스 제거 후보 | 대표 서비스 해제 차단; 삭제 성공 미관측 | 요청 일반 서비스 제거 후 목록 부재; 대표 서비스 변경과 구분 | {"경로":"부분","입력":"부분","근거":"부분","남은공백":"대표 서비스 해제 차단만, 일반 서비스 삭제 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 실제 삭제 미관측; 미지원으로 판정하지 않음 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| R · 프로필·제공 서비스·마켓 상품 | 프로필 값 및 별도 상품 판매중 표시 | 요청 대상의 상태/값 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"프로필/마켓 별도 자원 상세 및 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 개별 서비스·상품 상세 및 오류 분기 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### SOOMGO-P06.1 · 내 소개 편집

[R03 SOOMGO-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 활동명 · 내 소개 편집 | 문자열 | 미확인 | 30자 maxlength | input name=nickName, maxlength=30 (R05 DOM 기록) | nickName | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 한 줄 소개 · 내 소개 편집 | 문자열 | 미확인 | 80자 maxlength; DOM name=introduce | textarea name=introduce, maxlength=80 (R05 DOM 기록) | intro | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 연락 시작 시간 (고객 연락 가능 시간; 수업 일정이나 레슨 가능 시간과 동일성 미확인) · 내 소개 편집 | 선택 | 미확인 | 24개, 1시간 단위 | 미확인 | basic.callStartTm | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 연락 종료 시간 (고객 연락 가능 시간; 수업 일정이나 레슨 가능 시간과 동일성 미확인) · 내 소개 편집 | 선택 | 미확인 | 24개, 1시간 단위 | 미확인 | basic.callEndTm | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 직원 수 (사업자/고수 직원 수(본인 포함), 클래스 참여 인원과 다름(스크린샷 직접 확인)) · 내 소개 편집 | 선택 | 미확인 | 전체 선택지 미확인 | 미확인 | additional.staffs | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 홈페이지 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| Facebook 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| X 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| Instagram 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 블로그 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |
| 카카오스토리 링크 · 내 소개 편집 | URL | 미확인 | 형식/선택 조건 미확인 | 미확인 | links[].type/url | R04_재입력, R05_영상, R05_기술, R04_직접재판독; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 초기 저장 비활성; 같은 값 재입력 후에도 활성 | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| 닫기 확인창의 값 변경 여부 조건 미해결 | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### SOOMGO-P06.2 · 서비스 상세 설명

[R03 SOOMGO-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 서비스 상세 설명 · 서비스 상세 설명 | 문자열 | 미확인 | 최소 30자, 200자 이상 권장 | 미확인 | serviceDescription | R04_재입력, R05_영상, R05_기술; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |

### SOOMGO-P06.3 · 경력

[R03 SOOMGO-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-3) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 총 경력 기간 · 경력 | 선택 | 미확인 | 범위 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 경력사항 · 경력 | 목록 | 미확인 | 0/10 카운터; 상세 폼 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### SOOMGO-P06.4 · 활동 지역·범위

[R03 SOOMGO-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-4) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 활동 지역 · 활동 지역·범위 | 주소 | 미확인 | 상세 편집 미관측 | 미확인 | 미확인 | R04_재입력, R04_이전; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 활동 가능 범위 · 활동 지역·범위 | 숫자/선택 미확인 | 미확인 | km | 미확인 | 미확인 | R04_재입력, R04_이전; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### SOOMGO-P07.1.1 · 검색·선택 상태

[R03 SOOMGO-P07.1.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 서비스 검색 · 서비스 추가 | 문자열 | 미확인 | 검색 결과 목록 변화; autocomplete off | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R03_대조; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 제공 서비스 선택 · 서비스 추가 | 복수 선택 | 미확인 | 3/20→4/20 표시; 상한 집행 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R03_대조; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 대표 보컬 레슨 체크 해제 시 차단 | R04_이전, R05_영상, R05_기술, R03_대조 |
| 미선택 항목 선택 시 등록 버튼 활성; 저장 미확인 | R04_이전, R05_영상, R05_기술, R03_대조 |
| 미선택 서비스 선택 3→4/20, 다시 해제 4→3/20 후 버튼 활성 유지(R03 SG-2-2 00:15.5~00:16.5). 버튼 활성과 내용 변경 일치 단정 금지. | R04_이전, R05_영상, R05_기술, R03_대조 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| SOOMGO-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01) |
| SOOMGO-P01.1 · 고수 계정 메뉴 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p01-1) |
| SOOMGO-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p02) |
| SOOMGO-P03 · 고객 모드 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03) |
| SOOMGO-P03.1 · 고객 계정 메뉴 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P03.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p03-1) |
| SOOMGO-P04 · 최초 고수 준비 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p04) |
| SOOMGO-P05 · 고수 요청·견적 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p05) |
| SOOMGO-P06 · 고수 프로필 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06) |
| SOOMGO-P06.5 · 포트폴리오 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P06.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-5) |
| SOOMGO-P06.6 · 기타 프로필 구역 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P06.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p06-6) |
| SOOMGO-P07 · 제공 서비스 관리 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07) |
| SOOMGO-P07.1 · 서비스 추가 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P07.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1) |
| SOOMGO-P07.1.2 · 대표 서비스 해제 차단 안내 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P07.1.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p07-1-2) |
| SOOMGO-P08 · 서비스별 질문지 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p08) |
| SOOMGO-P09 · 공개 프로필 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p09) |
| SOOMGO-P10 · 마켓 상품 관리 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p10) |
| SOOMGO-P11 · 스마트견적 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 SOOMGO-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#soomgo-p11) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/soomgo.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_숨고_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L251-L269) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_숨고_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 고수 계정, 로그인 상태","등록물 상태":"대표 서비스 보컬 레슨 등록됨, 선택 서비스 3/20","관측일":"영상 12/10, DOM 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/1-1_숨고_고수_프로필_진입.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/1-2-1_내_소개_편집과_프로필_미리보기.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/1-2-2_경력_입력_화면.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/1-2-3_서비스_상세_설명_편집.mp4) / [6](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/2-1_제공_서비스와_서비스_추가_진입.mp4) / [7](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/숨고/2-2_보컬_레슨_검색과_선택_상태.mp4) |
| R05_기술 | 12/11 로그인된 고수 프로필의 내 소개 편집과 제공 서비스의 서비스 추가 화면에서 Elements와 접근성 트리를 확인했다. 경력·서비스 상세 설명 및 서비스 선택 변경은 12/10 촬영본을 대조했다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_재입력 | R04 지정 고수 계정(본인 아님), 같은 값 재저장; R05 본인 고수 계정; 요청 원문/행동 로그 임시 폴더; 영상·원문 직접 재판독 전 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_숨고_같은값_재저장_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-reentry-20261211) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_숨고_같은값_재저장_화면녹화_상세보고서_v0.1.md) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/soomgo-mvp-20261210/02_intro_modal_open.png) |

## 미확인 및 검증 범위

- 제공 서비스 추가 저장 및 일반 서비스 제거
- 레슨 등록 대상과 마켓/견적/프로필의 관계에 대한 범위 합의
- 마켓 상세·바로예약·서비스별 가격·활동 지역 및 기타 폼
- 편집 닫기 조건 차이와 서버 검증/원시 요청 보존
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
