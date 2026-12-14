# 크몽 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](kmong.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json).

기존 조사에서 식별한 등록물 및 상태 유지.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
KMONG_P01["P01 대표 홈<br/>https://kmong.com/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 로그인(K10)"]
KMONG_P01_1["P01.1 계정 메뉴<br/>부모 홈 URL 미확인<br/>관측: 로그인 / 기존 TEMP(랩 레슨)"]
KMONG_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P03["P03 전문가 관리 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P04["P04 전문가 인증<br/>미확인<br/>관측: 로그인(보고)"]
KMONG_P05["P05 프로필 관리<br/>미확인<br/>관측: 로그인(보고)"]
KMONG_P06["P06 내 서비스<br/>https://kmong.com/my-gigs<br/>관측: 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
KMONG_P06_1["P06.1 상태별 목록<br/>부모 P06<br/>관측: 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
KMONG_P06_2["P06.2 제출 취소 확인<br/>부모 P06<br/>관측: 로그인(보고) / 기존 TEMP→WAITING→TEMP(보고)"]
KMONG_P06_3["P06.3 더보기 메뉴 후보<br/>부모 P06 후보<br/>관측: 관측 상태 미확인"]
KMONG_P06_4["P06.4 삭제 확인 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P07["P07 신규 등록<br/>미확인<br/>관측: 로그인(보고)"]
KMONG_P08["P08 서비스 편집<br/>https://kmong.com/my-gigs/edit/{gigId} (R03 비고/관측 여부는 근거 참조)<br/>관측: 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
KMONG_P08_1["P08.1 제목 편집<br/>부모 P08<br/>관측: 로그인 / 기존 TEMP(랩 레슨)"]
KMONG_P08_2["P08.2 상세 정보<br/>부모 P08<br/>관측: 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
KMONG_P08_2_1["P08.2.1 지역 조건부 폼<br/>https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId=15&subCategoryId=1507&thirdCategory…<br/>관측: 로그인(보고) / 기존 보컬 TEMP 편집"]
KMONG_P08_3["P08.3 가격 정보<br/>부모 P08<br/>관측: 로그인(기존 기록) / 기존 랩 레슨 TEMP"]
KMONG_P08_3_1["P08.3.1 패키지·추가 가격 옵션<br/>부모 P08 (보컬 쿼리 P08.2.1)<br/>관측: 로그인(보고) / 기존 보컬 TEMP 편집"]
KMONG_P08_4["P08.4 판매 핵심 정보<br/>부모 P08<br/>관측: 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
KMONG_P08_5["P08.5 추가 정보<br/>부모 P08<br/>관측: 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
KMONG_P08_6["P08.6 임시저장 안내<br/>부모 P08<br/>관측: 로그인 / 기존 TEMP 대상; 목록 승인 전 1·판매중 3"]
KMONG_P08_7["P08.7 제출 확인<br/>부모 P08<br/>관측: 로그인(보고) / 기존 TEMP→WAITING→TEMP(보고)"]
KMONG_P08_8["P08.8 제출 결과·오류 안내 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P09["P09 공개 서비스 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P07_FORM["P07-FORM 신규 입력 폼(연결 미확인)<br/>미확인<br/>관측: 관측 상태 미확인"]
KMONG_P01 -.->|"공통 · 계정<br/>K10 로그인 전문가<br/>계정 아이콘에 마우스 올리기"| KMONG_P01_1
KMONG_P06 -.->|"C · 신규 서비스(없음)<br/>K5NEW 전문가 로그인<br/>서비스 등록하기"| KMONG_P07
KMONG_P07 -.->|"C · 신규 보컬 레슨<br/>K5NEW 15/1507/150701<br/>제목 입력 및 1→2→3차 분류 선택"| KMONG_P07_FORM
KMONG_P06 -.->|"R · 본인 서비스 목록<br/>K11 기존 전문가<br/>상태별 목록 확인"| KMONG_P06_1
KMONG_P06 -.->|"R/U · 기존 TEMP 서비스<br/>K10/K11 랩; K5OLD 보컬 별도<br/>대상 편집 링크 선택"| KMONG_P08
KMONG_P08 -.->|"U · 기존 TEMP<br/>K10/K11 랩<br/>제목 편집 선택"| KMONG_P08_1
KMONG_P08_1 -.->|"U · 기존 TEMP<br/>제목 값 입력<br/>변경하기 클릭"| KMONG_P08
KMONG_P08 -.->|"U · 기존 TEMP<br/>K11 랩<br/>설명·모집 형태·절차·준비사항 입력; 이미지 업로드"| KMONG_P08_2
KMONG_P08_2 -.->|"U · 기존 TEMP<br/>K5OLD 보컬, 오프라인<br/>온라인 선택"| KMONG_P08_2_1
KMONG_P08 -.->|"U · 기존 TEMP<br/>K11 랩, 3등급<br/>가격 및 기간·횟수·시간 입력"| KMONG_P08_3
KMONG_P08_3 -.->|"U · 기존 TEMP<br/>K5OLD 보컬, 패키지 ON<br/>패키지 설정 끄기"| KMONG_P08_3_1
KMONG_P08 -.->|"U · 기존 TEMP<br/>K11 랩<br/>키워드·FAQ·요청사항 입력"| KMONG_P08_4
KMONG_P08 -.->|"U · 기존 TEMP<br/>K11 랩<br/>요약·커리큘럼·요일/시간 입력"| KMONG_P08_5
KMONG_P08 -.->|"U · 기존 TEMP<br/>K11 랩 입력 후<br/>임시 저장하기"| KMONG_P08_6
KMONG_P08_6 -.->|"R · 기존 TEMP<br/>저장 안내 이후<br/>별도로 내 서비스 목록 이동(정확 행동 미확인)"| KMONG_P06
KMONG_P08 -.->|"C · 기존 TEMP(신규 아님)<br/>K09 랩<br/>제출하기"| KMONG_P08_7
KMONG_P06 -.->|"U · WAITING<br/>K09 랩<br/>제출 취소"| KMONG_P06_2
KMONG_P06_2 -.->|"U · WAITING<br/>K09 확인<br/>제출 취소하기"| KMONG_P06
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| KMONG-P01 · 대표 홈 | 페이지 | https://kmong.com/ (R03 비고/관측 여부는 근거 참조) [X] / 기존 보고: https://kmong.com/ | 로그인: 로그인(K10); 계정: 기존 전문가 계정(K10); 준비: 전문가 프로필 등록·인증 완료 표시(K10); 등록물: 홈에서 대상 등록물 상태 미확인; 기타: 첫 판매 준비 진행률 80%(K10) | X — 홈→관리 전체 경로 미관측 · [R03 KMONG-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01) |
| KMONG-P01.1 · 계정 메뉴 | 메뉴 / KMONG-P01 | 부모 홈 URL 미확인 [X] | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 권한 관측; 인증·프로필 개별 완료 여부 미확인; 등록물: 기존 TEMP(랩 레슨); 기타: 15/1507/150702 | △ — 계정 메뉴 표시(기존 보고), 관리 선택 미확인 · [R03 KMONG-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01-1) |
| KMONG-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 로그인·복귀 미관측 · [R03 KMONG-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p02) |
| KMONG-P03 · 전문가 관리 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 별도 전문가 관리 페이지→내 서비스 미확인 · [R03 KMONG-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p03) |
| KMONG-P04 · 전문가 인증 | 페이지 | 미확인 [X] | 로그인: 로그인(보고); 계정: 전문가 계정(신규 여부 미확인); 준비: 인증·프로필 화면 접근; 완료 여부 미확인; 등록물: 미확인; 기타: 준비 경로 관찰 기록 | △ — 인증 안내 접근 기록; 완료 전후 차이 미확인 · [R03 KMONG-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p04) |
| KMONG-P05 · 프로필 관리 | 페이지 | 미확인 [X] | 로그인: 로그인(보고); 계정: 전문가 계정(신규 여부 미확인); 준비: 인증·프로필 화면 접근; 완료 여부 미확인; 등록물: 미확인; 기타: 준비 경로 관찰 기록 | △ — 프로필 접근·완료 상태 STEP02; 최초 준비/저장 전이 미확인 · [R03 KMONG-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p05) |
| KMONG-P06 · 내 서비스 | 페이지 | https://kmong.com/my-gigs [△] | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 인증 완료·프로필 등록 완료 표시(첫 판매 준비 진행률 80%; 프로필 전체 완성도 미확인); 등록물: 기존 TEMP 대상; 목록 승인 전 1·판매중 3; 기타: 전문가 모드; 랩 레슨 분류(보고) | △ — C 신규 폼 보고, R/U 목록·기존 편집 확인, D 메뉴 미확인(K01,K03; STEP02 KS1) · [R03 KMONG-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) |
| KMONG-P06.1 · 상태별 목록 | 탭 / KMONG-P06 | 부모 P06 [△] | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 인증 완료·프로필 등록 완료 표시(첫 판매 준비 진행률 80%; 프로필 전체 완성도 미확인); 등록물: 기존 TEMP 대상; 목록 승인 전 1·판매중 3; 기타: 전문가 모드; 랩 레슨 분류(보고) | △ — 상태별 목록 표시; 탭 변경·대상 필터 미확인 · [R03 KMONG-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-1) |
| KMONG-P06.2 · 제출 취소 확인 | 팝업 / KMONG-P06 | 부모 P06 [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 인증·프로필 개별 상태 미확인; 등록물: 기존 TEMP→WAITING→TEMP(보고); 기타: 랩 레슨; 취소/제출 한도(보고) | △ — 기존 WAITING→TEMP 취소 보고(K09), 원본 미보존. D 아님 · [R03 KMONG-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-2) |
| KMONG-P06.3 · 더보기 메뉴 후보 | 메뉴 후보 / KMONG-P06 | 부모 P06 후보 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | △ — 더보기 후보 버튼만; 삭제 메뉴 미확인 · [R03 KMONG-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-3) |
| KMONG-P06.4 · 삭제 확인 후보 | 화면 후보 / KMONG-P06 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 삭제 확인 및 결과 미관측 · [R03 KMONG-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-4) |
| KMONG-P07 · 신규 등록 | 페이지 | 미확인 [X] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 인증·프로필 개별 완료 상태 미확인; 등록물: 신규 등록 폼; 생성 시점 미확인; 기타: 취미→보컬·랩→보컬(15/1507/150701) | △ — 신규 제목·분류→폼 보고; 새 객체 생성 미확인 · [R03 KMONG-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) |
| KMONG-P08 · 서비스 편집 | 페이지 | https://kmong.com/my-gigs/edit/{gigId} (R03 비고/관측 여부는 근거 참조) [△] / 기존 보고: https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId} | 로그인: 로그인(기존 기록); 계정: 기존 R02 전문가 계정; 준비: 편집 접근 가능; 인증·프로필 전체 완료 미확인; 등록물: 기존 랩 레슨 TEMP; 기타: 저장·제출 차단; 지역/패키지 관측 | △ — 기존 편집/저장 안내 확인(K01,K03), C 생성/심사 및 R/U 동일 ID 연속 공백 · [R03 KMONG-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) |
| KMONG-P08.1 · 제목 편집 | 팝업 / KMONG-P08 | 부모 P08 [△] | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 권한 관측; 인증·프로필 개별 완료 여부 미확인; 등록물: 기존 TEMP(랩 레슨); 기타: 15/1507/150702 | △ — 제목 변경 즉시 PUT 보고(K10); 실제 원문·변경값 재조회 연속 미확인 · [R03 KMONG-P08.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-1) |
| KMONG-P08.2 · 상세 정보 | 영역 / KMONG-P08 | 부모 P08 [△] / 기존 보고: 상위 서비스 편집 URL | 로그인: 로그인(기존 기록); 계정: 기존 R02 전문가 계정; 준비: 편집 접근 가능; 인증·프로필 전체 완료 미확인; 등록물: 기존 랩 레슨 TEMP; 기타: 저장·제출 차단; 지역/패키지 관측 | △ — 상위 P08 참조; 상세 영역 K01, 모든 저장 결과 미확인 · [R03 KMONG-P08.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2) |
| KMONG-P08.2.1 · 지역 조건부 폼 | 영역 / KMONG-P08.2 | https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150701 (부모) [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 인증·프로필 개별 완료 상태 미확인; 등록물: 기존 보컬 TEMP 편집; 기타: 15/1507/150701, 처음 오프라인·3종 패키지 | △ — R03 이전 영상 온라인↔오프라인 분기 확인; 상위 저장 P08 미완 · [R03 KMONG-P08.2.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2-1) |
| KMONG-P08.3 · 가격 정보 | 영역 / KMONG-P08 | 부모 P08 [△] / 기존 보고: 상위 서비스 편집 URL | 로그인: 로그인(기존 기록); 계정: 기존 R02 전문가 계정; 준비: 편집 접근 가능; 인증·프로필 전체 완료 미확인; 등록물: 기존 랩 레슨 TEMP; 기타: 저장·제출 차단; 지역/패키지 관측 | △ — 가격 K02/K03/K04, 상위 P08 저장·재조회 참조 · [R03 KMONG-P08.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3) |
| KMONG-P08.3.1 · 패키지·추가 가격 옵션 | 영역 / KMONG-P08.3 | 부모 P08 (보컬 쿼리 P08.2.1) [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 인증·프로필 개별 완료 상태 미확인; 등록물: 기존 보컬 TEMP 편집; 기타: 15/1507/150701, 처음 오프라인·3종 패키지 | △ — R03 이전 패키지 off 분기; 추가 옵션/저장 결과 미확인, P08 참조 · [R03 KMONG-P08.3.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3-1) |
| KMONG-P08.4 · 판매 핵심 정보 | 영역 / KMONG-P08 | 부모 P08 [△] / 기존 보고: 상위 서비스 편집 URL | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 인증 완료·프로필 등록 완료 표시(첫 판매 준비 진행률 80%; 프로필 전체 완성도 미확인); 등록물: 기존 TEMP 대상; 목록 승인 전 1·판매중 3; 기타: 전문가 모드; 랩 레슨 분류(보고) | △ — 상위 P08 저장·제출 참조; 구역별 재조회 미확인 · [R03 KMONG-P08.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-4) |
| KMONG-P08.5 · 추가 정보 | 영역 / KMONG-P08 | 부모 P08 [△] / 기존 보고: 상위 서비스 편집 URL | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 인증 완료·프로필 등록 완료 표시(첫 판매 준비 진행률 80%; 프로필 전체 완성도 미확인); 등록물: 기존 TEMP 대상; 목록 승인 전 1·판매중 3; 기타: 전문가 모드; 랩 레슨 분류(보고) | △ — K05 커리큘럼·가능일 표시, 상위 P08 재조회 참조 · [R03 KMONG-P08.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-5) |
| KMONG-P08.6 · 임시저장 안내 | 알림 / KMONG-P08 | 부모 P08 [△] | 로그인: 로그인; 계정: 기존 전문가 계정; 준비: 전문가 인증 완료·프로필 등록 완료 표시(첫 판매 준비 진행률 80%; 프로필 전체 완성도 미확인); 등록물: 기존 TEMP 대상; 목록 승인 전 1·판매중 3; 기타: 전문가 모드; 랩 레슨 분류(보고) | △ — 기존 초안 저장 알림 K03 및 목록 보고; 신규 저장과 동일 ID 재조회 미확인 · [R03 KMONG-P08.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-6) |
| KMONG-P08.7 · 제출 확인 | 팝업 / KMONG-P08 | 부모 P08 [△] / 기존 보고: 상위 편집 URL | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 인증·프로필 개별 상태 미확인; 등록물: 기존 TEMP→WAITING→TEMP(보고); 기타: 랩 레슨; 취소/제출 한도(보고) | △ — K09 확인란 및 제출 보고, 원본 미보존 · [R03 KMONG-P08.7](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-7) |
| KMONG-P08.8 · 제출 결과·오류 안내 후보 | 화면 후보 / KMONG-P08 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | △ — WAITING 결과 보고만; 실제 결과/오류 화면 원본 미확인 · [R03 KMONG-P08.8](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-8) |
| KMONG-P09 · 공개 서비스 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 시연 대상 공개 상세 및 재조회 미확인 · [R03 KMONG-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p09) |
| KMONG-P07-FORM · 신규 입력 폼(연결 미확인) | 별도 화면 후보 | 미확인 [X] | 범위: R05 영상 3-1 화면 기록. 앞 신규 세션과 같은 ID인지 미확인. 3-2는 R03 대조에서 기존 편집 URL 확인, 신규 분기 증거로 쓰지 않음. | R01 기존 예시 후보; 공식 ID 아님 · [R03 KMONG-P07-FORM](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | KMONG-P01 | K10 로그인 전문가 | 사용자 · 계정 아이콘에 마우스 올리기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P01.1 · 계정 메뉴 표시; 이후 관리 전이 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 계정 | KMONG-P01.1 | 로그인 | 미확인(사용자 또는 플랫폼) · 전문가 관리 진입 동작 미확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 도착 및 연속 전이 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 계정 | KMONG-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인 및 복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 화면·조건·결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 계정 | KMONG-P04 | K5P 기존 전문가 | 사용자 · 인증 안내 접근 기록 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 필수 조건 및 완료 후 경로 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 계정 | KMONG-P05 | K5P 기존 전문가 | 사용자 · 프로필 관리 접근 기록 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 준비 완료 및 저장 영향 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 신규 서비스(없음) | KMONG-P06 | K5NEW 전문가 로그인 | 사용자 · 서비스 등록하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P07 · 제목·카테고리 폼 진입 보고; URL 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 신규 보컬 레슨 | KMONG-P07 | K5NEW 15/1507/150701 | 사용자 · 제목 입력 및 1→2→3차 분류 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P07-FORM · 입력 폼 표시 보고; 연속성·생성 시점 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 신규 서비스 | KMONG-P07-FORM | 신규 폼 | 미확인(사용자 또는 플랫폼) · 임시 저장하기/제출하기 버튼 표시 보고 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 신규 생성·접수 실행 미관측 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP(신규 아님) | KMONG-P08 | K09 랩 | 사용자 · 제출하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.7 · 확인란 2개 보고; 원본 미보존 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-7) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08.7 | K09 확인 후 | 사용자 · 제출하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · WAITING 응답 보고; 직후 화면 및 URL 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-7) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| WAITING | KMONG-P08.8 | 심사 접수 이후 | 플랫폼 · 플랫폼 심사 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 공개 여부·P09 연결 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-8) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 서비스 목록 | KMONG-P06 | K11 기존 전문가 | 사용자 · 상태별 목록 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P06.1 · 전체·승인 전·판매중·비승인·판매 중지 탭/건수 표시; 필터 전이 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP 서비스 | KMONG-P06 | K10/K11 랩; K5OLD 보컬 별도 | 사용자 · 대상 편집 링크 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08 · 편집 화면과 기존 값 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08.6 | 저장 안내 이후 | 사용자 · 별도로 내 서비스 목록 이동(정확 행동 미확인) | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P06 · 최근 임시저장 시각 갱신 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-6) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 기존 TEMP 서비스 | KMONG-P06 | K10/K11 랩; K5OLD 보컬 별도 | 사용자 · 대상 편집 링크 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08 · 편집 화면과 기존 값 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K10/K11 랩 | 사용자 · 제목 편집 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.1 · 제목 편집 팝업 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08.1 | 제목 값 입력 | 사용자 · 변경하기 클릭 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08 · 즉시 전체 20모듈 PUT 보고; 동일 ID 독립 재조회 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K11 랩 | 사용자 · 설명·모집 형태·절차·준비사항 입력; 이미지 업로드 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.2 · 화면 값 및 업로드 200 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08.2 | K5OLD 보컬, 오프라인 | 사용자 · 온라인 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.2.1 · 미팅 장소로 바뀜; R03 이전 판독 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K11 랩, 3등급 | 사용자 · 가격 및 기간·횟수·시간 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.3 · 활성 등급 값 변경; 상위 저장 참조 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08.3 | K5OLD 보컬, 패키지 ON | 사용자 · 패키지 설정 끄기 | HTML id="package-type-switch" (기존 편집 조건) | KMONG-P08.3.1 · STANDARD 활성, 나머지 회색; 저장값 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K11 랩 | 사용자 · 키워드·FAQ·요청사항 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.4 · 입력 및 저장 반영 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-4) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K11 랩 | 사용자 · 요약·커리큘럼·요일/시간 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.5 · 입력 및 저장 반영 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-5) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| 기존 TEMP | KMONG-P08 | K11 랩 입력 후 | 사용자 · 임시 저장하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P08.6 · 저장 안내, PUT 200 및 TEMP 유지 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-6) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| WAITING | KMONG-P06 | K09 랩 | 사용자 · 제출 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P06.2 · 확인창 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| WAITING | KMONG-P06.2 | K09 확인 | 사용자 · 제출 취소하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | KMONG-P06 · TEMP 복귀·당일 제출수 유지 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| SELLING | KMONG-P06 | 판매중 행 | 사용자 · 편집하기 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 클릭·재심사/반영 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| SELLING | KMONG-P06 | 판매중 행 | 사용자 · 더보기 버튼 표시(클릭 미확인) | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 삭제 메뉴·확인·결과 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| TEMP | KMONG-P06 | 기존 초안 | 미확인(사용자 또는 플랫폼) · 삭제 동작 미확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 지원 여부·동일 대상 부재 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 신규 서비스 1건 | R05 신규 서비스 작성 폼까지(저장 미실행); R04 별도 기존 TEMP 재입력 저장·재조회; 12/09 별도 기존 TEMP 심사 대기 보고. 신규 서비스의 완료로 합산하지 않음. | 요청 결과별로 동일 초안·저장값 / 심사 접수·대상 / SELLING·공개 확인 | {"경로":"부분","입력":"부분","근거":"부분","남은공백":"신규 결과 미관측, 기존 초안 저장 및 12/09 접수 보고 별개","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 신규 연속 실행·심사 결과 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| U · 기존 TEMP 서비스 | 20개 모듈 저장 및 기존 12개 값 일치, 신규 8개 반영 보고 | 동일 초안의 요청값 저장 후 재조회 일치 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"TEMP 대상만, 타 분류 및 판매 중 분기/조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 관측 카테고리 및 TEMP 한정; 판매 중 수정·재심사 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| D · 서비스 | 미관측 | 같은 대상 삭제 후 재조회 부재; 판매 중지·제출 취소와 구별 | {"경로":"미관측","입력":"미관측","근거":"미관측","남은공백":"삭제 실행 경로/대상 상태 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 삭제 전체 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| R · 내 서비스 목록·편집 | TEMP 및 목록 임시 저장 시각, 상태별 건수 표시 | 요청 대상과 상태/내용 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"목록 필터 조건·대상별 조회 및 원본 전수 확인 미완","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 목록 상태 필터 매핑 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### KMONG-P05 · 프로필 관리

[R03 KMONG-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p05) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 활동 지역 · 프로필 항목(파일명 기반, 상세 미기록) | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | 미확인 | 미확인 | K_V; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 총 경력 · 프로필 항목(파일명 기반, 상세 미기록) | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | 미확인 | 미확인 | K_V; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 학력 · 프로필 항목(파일명 기반, 상세 미기록) | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | 미확인 | 미확인 | K_V; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 소개 · 프로필 항목(파일명 기반, 상세 미기록) | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | 미확인 | 미확인 | K_V; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 상세 경력 · 프로필 항목(파일명 기반, 상세 미기록) | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | 미확인 | 미확인 | K_V; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### KMONG-P07 · 신규 등록

[R03 KMONG-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 제목 · 신규 등록 | 한 줄 문자열 | 필수 표시 | 최소 10자 안내, 30자 카운터, 특수문자 제한 안내(신규 영상 기록에는 허용문자 목록 미기록) | 미확인 | 미확인 | K_V; R05 신규 제목·분류 화면 관측 보고; 실제 DOM 및 서버 집행 미확인 |
| 1차 카테고리 · 신규 등록 | 단계별 단일 선택 | 필수 표시 | 취미 레슨 선택 | 미확인 | 미확인 | K_V; R05 신규 제목·분류 화면 관측 보고; 실제 DOM 및 서버 집행 미확인 |
| 2차 카테고리 · 신규 등록 | 단계별 단일 선택 | 필수 표시 | 1차에 종속; 보컬·랩 레슨 선택 | 미확인 | 미확인 | K_V; R05 신규 제목·분류 화면 관측 보고; 실제 DOM 및 서버 집행 미확인 |
| 3차 카테고리 · 신규 등록 | 단계별 단일 선택 | 보컬 분류 필수 표시 | 2차에 종속; 보컬 레슨 선택; 다른 분류의 하위 단계 미확인 | 미확인 | 미확인 | K_V; R05 신규 제목·분류 화면 관측 보고; 실제 DOM 및 서버 집행 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 상위 분류에 따라 다음 목록 표시 | R04_이전, R05_영상, R05_기술 |

폼 공백: 신규 생성 시점·URL·저장 요청

### KMONG-P08 · 서비스 편집

[R03 KMONG-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 카테고리 · 제목·카테고리 | 코드 3단 | 메타 필수 | 기존 랩 15/1507/150702, 보컬 15/1507/150701; 변경하기 버튼은 표시됨; isOverwritable:false 기록, 실제 카테고리 변경 클릭/허용 여부 미확인 | 미확인 | 미확인 | K_B, K_M, K_N2, K_E1, K_E12; 기존 조사 정의; 독립 확인 전 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 카테고리 변경 불가 isOverwritable:false(기존 초안 조건) | R04_재입력, R05_영상, R05_기술, R03_대조 |
| 제목 변경도 전체 스냅샷 PUT 보고 | R04_재입력, R05_영상, R05_기술, R03_대조 |
| 제목/설명/검색 키워드별 금지어 목록 응답(관측 17/9/6개, R05 조건); 실제 차단/최신 목록 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조 |

### KMONG-P08.1 · 제목 편집

[R03 KMONG-P08.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 제목 · 제목·카테고리 | 문자열 | 필수 | 10~30자; 특수문자 : + - # / . ( ) 허용; 제목 금지어 별도 응답 | 미확인 | 제출 필드 미확인 | K_A, K_M, K_N2, K_V2, K_E5, K_E18; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### KMONG-P08.2 · 상세 정보

[R03 KMONG-P08.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 서비스 설명 · 상세 정보 | HTML 문자열/서식 편집기 | 필수 | 100~20,000자(태그 제외 표시); 화면 안내 꺾쇠(&lt;)·백틱 금지; 금지어 응답 별도 | 미확인 | DESCRIPTION.description | K_S, K_M, K_N2, K_E1; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 모집 형태 · 상세 정보 | 선택 그룹 | 필수 | 개인레슨·그룹교육·기업강의. 화면 개인레슨/단일 선택 기록, 응답 최대 선택 제한 없음 기록: 실제 복수 선택 가능 여부 미확인 | 미확인 | METADATA.gigMetaGroups[].gigMetaGroupItems[] | K_D0, K_V2, K_E1, K_Q2; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 메인 이미지 · 상세 정보 | 파일 배열 | 필수 | 1~4장; 652×488px PNG/JPG 안내, 추가·삭제·순서 변경 안내. 실제 거부 경계 미검증 | 미확인 | MAIN_GALLERY.items[] | K_E2, K_M, K_B; R04 12/11 스크린샷 직접 대조(화면 안내) + R04/R05 메타 보고(개수) |
| 상세 이미지 · 상세 정보 | 파일 배열 | 선택 | 0~9장; 가로 652~2000px, 세로 3000px 이하, PNG/JPG/GIF | 미확인 | IMAGE_GALLERY.items[] | K_E2, K_M; R04 12/11 스크린샷 직접 대조(화면 안내) + R04/R05 메타 보고(개수) |
| 동영상 · 상세 정보 | 파일 배열 | 선택 | 0~6개; 합계 500MB 이하, MP4 | 미확인 | VIDEO_GALLERY.items[] | K_E2, K_M; R04 12/11 스크린샷 직접 대조(화면 안내) + R04/R05 메타 보고(개수) |
| 서비스 제공 절차 · 상세 정보 | HTML 문자열 | 필수 | 50~20,000자 | 미확인 | DESCRIPTION_PROGRESS.description | K_M, K_B, K_V; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 의뢰인 준비사항 · 상세 정보 | HTML 문자열 | 필수 | 50~20,000자 | 미확인 | DESCRIPTION_PREPARATION.description | K_M, K_B, K_V; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 온라인/오프라인에 따라 입력 구성 변경 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 상세 위치 조건은 화면/JS, 서버 집행 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### KMONG-P08.2.1 · 지역 조건부 폼

[R03 KMONG-P08.2.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-2-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 진행 방식 · 상세 정보 | 온라인/오프라인 선택 | 지역 모듈 필수 | 장소 최대 5곳; 선택에 따라 하위 폼 전환 | 미확인 | GIG_PLACE.places[].isOnline | K_M, K_E3, K_Q; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 지역 · 상세 정보 | 드롭다운 | 오프라인 필수 표시 | 상위 지역 코드, 관측 예 강남/서초; 전체 선택지 미기록 | 미확인 | GIG_PLACE.places[].rootPlaceId | K_E3, K_N2, K_Q2; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 상세 지역 · 상세 정보 | 드롭다운 | 오프라인 필수 표시 | 지역 종속; 관측 예 신사. R03 지역 선택 후 상세 지역 필수 표시 | 미확인 | GIG_PLACE.places[].subPlaceId | K_E3, K_Q2, K_N2; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 상세 주소 · 상세 정보 | 문자열 | 오프라인·협의 불가에서 필수 표시 | 공란 시 입력 경고 직접 확인; 협의 가능일 때의 완화는 정적 JS 기록(D0), 실행 미검증 | 미확인 | GIG_PLACE.places[].location | K_E3, K_D0; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 상호 협의 가능 · 상세 정보 | 스위치 | 미확인 | OFF 화면 확인; 상세 주소 조건은 정적 기록만 | 미확인 | 미확인 | K_E3, K_D0; 기존 조사 정의; 독립 확인 전 |
| 온라인 미팅 장소 · 상세 정보 | 문자열 | 미확인 | 온라인 선택 시 표시(R03 재판독). R04 12/09 공란 저장·제출 성공 기록 1사례, 일반화 금지 | 미확인 | 미확인 | K_Q, K_S; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |

### KMONG-P08.3 · 가격 정보

[R03 KMONG-P08.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 패키지로 설정 · 가격 정보 | 체크박스 기반 스위치 | 선택 | ON STANDARD/DELUXE/PREMIUM, OFF STANDARD만 활성. 나머지 표시값 회색 유지, 실제 저장·복원 미확인 | HTML id="package-type-switch", role=switch, input type=checkbox (기존 TEMP 편집 관측) | PACKAGE_OPTION_GROUP.packageType (기존 편집 메타 보고) | K_Q, K_V2, K_E4, R05_기술; 기존 조사 정의; 독립 확인 전 |
| 패키지 제목 · 가격 정보 | 문자열 | 활성 등급별 필수 | 1~20자 | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 패키지 설명 · 가격 정보 | 문자열 | 활성 등급별 필수 | 1~60자 | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 금액(VAT 포함) · 가격 정보 | 숫자 | 활성 등급별 필수 | 5,000~99,900,000원, 1,000원 단위(서버 메타). 최소 5,000원·1,000원 단위는 E14 화면 도움말에서도 확인; 천 단위 쉼표 표시 | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_A, K_E14; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 작업 기간 · 가격 정보 | 드롭다운 | 활성 등급별 필수 | 1~90일(메타) | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 수정 횟수 · 가격 정보 | 드롭다운 | 활성 등급별 필수 | 0~15회(메타) | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 1회당 레슨시간 · 가격 정보 | 드롭다운 | 활성 등급별 필수 | 30~540분, 15분 단위(메타) | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 레슨 횟수 · 가격 정보 | 드롭다운 | 활성 등급별 필수 | 1~50회(메타) | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 준비물 제공 포함 · 가격 정보 | 체크/수량 | 선택 | 1~30세트(메타), 수량 활성화 후 UI/전송 미관측 | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 강의실 제공 포함 · 가격 정보 | 체크/수량 | 선택 | 1~30시간(메타), 수량 활성화 후 UI/전송 미관측 | 미확인 | PACKAGE_OPTION_GROUP.packages[] | K_E4, K_M, K_V2, K_E19; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 수정 및 재진행 안내 · 가격 정보 | 문자열 | 메타 필수 | 20~20,000자. 수정 횟수 1회 이상인 사례에서 입력·저장. 전부 0회일 때 숨김/null은 JS 기록, 실제 수락 미확인 | 미확인 | REVISION.revision | K_M, K_B, K_D0; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 각 등급에 동일 행 반복; 전송 행별 키 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 패키지 OFF 시 DELUXE/PREMIUM 비활성; 이전 값 유지 미확인 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |
| 수정 횟수에 따른 REVISION 표시 조건 | R04_재입력, R05_영상, R05_기술, R03_대조, R04_직접재판독 |

### KMONG-P08.3.1 · 패키지·추가 가격 옵션

[R03 KMONG-P08.3.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-3-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 빠른 작업 · 가격 정보 | 추가 가격 옵션 | 선택 | 1~90일(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 추가 수정 · 가격 정보 | 추가 가격 옵션 | 선택 | 0~15회(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 레슨 시간 추가 · 가격 정보 | 추가 가격 옵션 | 선택 | 30~540분, 15분 단위(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 레슨 횟수 추가 · 가격 정보 | 추가 가격 옵션 | 선택 | 1~50회(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 준비물 제공 비용 추가 · 가격 정보 | 추가 가격 옵션 | 선택 | 1~30세트(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 강의실 제공 추가 · 가격 정보 | 추가 가격 옵션 | 선택 | 1~30시간(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 맞춤 옵션 · 가격 정보 | 추가 가격 옵션 | 선택 | 메타 범위 없음(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | 미확인 | PACKAGE_OPTION_GROUP.options[] | K_M, K_V2, K_E4; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |

### KMONG-P08.4 · 판매 핵심 정보

[R03 KMONG-P08.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-4) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 검색 키워드 · 판매 핵심 정보 | 문자열 배열 | 선택 | 0~5개, 각 20자; 꺾쇠(&lt;)·백틱 금지 안내; 금지어 응답 | 미확인 | SEARCH_KEYWORD.keywords[] | K_E7, K_M, K_V2, K_N2; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| FAQ 질문 · 판매 핵심 정보 | 반복 문자열 | 행 추가 시 필수 표시 | 최대 50건, 질문 각 255자 | 미확인 | FAQ.faqs[].question | K_E7, K_M; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| FAQ 답변 · 판매 핵심 정보 | 반복 문자열 | 행 추가 시 필수 표시 | 최대 50건, 답변 각 255자 | 미확인 | FAQ.faqs[].answer | K_E7, K_M; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 요청할 질문 · 판매 핵심 정보 | 반복 문자열 | 행 추가 시 필수 표시 | 255자 | 미확인 | GIG_INSTRUCTION.gigInstructions[].content | K_E8, K_M; 원본 08_core_instruction.png 직접 대조 + 저장 기록 |
| 답변 유형 · 판매 핵심 정보 | 선택 | 행 추가 시 필수 표시 | 서술형 관측; 전체 옵션 미확인 | 미확인 | 미확인 | K_E8, K_M; 기존 조사 정의; 독립 확인 전 |
| 필수로 요청할게요 · 판매 핵심 정보 | 스위치 | 선택 | 의뢰인의 답변 필수 여부. 판매자 필드 필수와 구분 | 미확인 | 미확인 | K_E8, K_B, K_M; 기존 조사 정의; 독립 확인 전 |
| 답변 선택지 · 판매 핵심 정보 | 배열(서버 구조) | 미확인 | selections 키 확인; 선택형 분기의 화면·필수·범위 미확인 | 미확인 | 미확인 | K_M; 기존 조사 정의; 독립 확인 전 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 전체 모듈은 선택이나 추가된 요청사항 행의 질문과 답변유형은 화면 필수 | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| 필수로 요청 스위치는 의뢰인 답변 요구 여부 | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### KMONG-P08.5 · 추가 정보

[R03 KMONG-P08.5](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-5) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 대상자 · 추가 정보 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | 미확인 | SUMMARY_RECOMMEND.items[].value | K_E8, K_E9, K_M, K_B; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 서비스 내용 · 추가 정보 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | 미확인 | SUMMARY_ACQUIRE.items[].value | K_E8, K_E9, K_M, K_B; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 준비물 · 추가 정보 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | 미확인 | SUMMARY_READY.items[].value | K_E8, K_E9, K_M, K_B; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 커리큘럼 설명 · 추가 정보 | 회차별 문자열 | 선택 모듈 | 최대 20회차, 각 20~500자, 꺾쇠(&lt;)·백틱 금지 안내 | 미확인 | CURRICULUM.curriculums[].description | K_E10, K_M, K_B, K_E20, K_E21; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 커리큘럼 이미지 · 추가 정보 | 이미지 추가 버튼 | 선택/필수 미확인 | 회차마다 이미지 추가 표시. 파일 규격·개수·업로드·서버 url 필드와의 매핑 미확인 | 미확인 | 미확인 | K_E10, K_E11, K_M; 기존 조사 정의; 독립 확인 전 |
| 커리큘럼 URL · 추가 정보 | 서버 구조 키 | 미확인 | curriculums[].url 존재 보고; 직접 URL 입력 칸인지 이미지 참조인지 미확인 | 미확인 | CURRICULUM.curriculums[].url | K_M, K_E10; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 가능 요일 · 추가 정보 | 드롭다운 | 선택 모듈 | 행 단위 반복; 화·목·토 3행 입력 후 재조회 확인; 전체 옵션/최대 행 미확인 | 미확인 | TIMETABLE.timetables[].dayOfWeek | K_E11, K_B, K_M, K_E20, K_E21; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 가능 시작 시간 · 추가 정보 | 드롭다운(시각) | 선택 모듈 | 요일별 시작 시간; 시간 범위·간격 미확인(validation null) | 미확인 | TIMETABLE.timetables[].availableTimes[].startTime | K_E11, K_M, K_E20, K_E21; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |
| 가능 종료 시간 · 추가 정보 | 드롭다운(시각) | 선택 모듈 | 요일별 종료 시간; 시작/종료 조합 제약 미확인 | 미확인 | TIMETABLE.timetables[].availableTimes[].endTime | K_E11, K_M, K_E20, K_E21; 서버 제공 메타 보고(R04 랩 / R05 보컬 조건); 실제 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 각 선택 모듈을 비워 임시 저장 가능한 보고 | R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### KMONG-P08.7 · 제출 확인

[R03 KMONG-P08.7](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-7) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 자격 증빙 안내 확인 · 제출 확인 팝업(12/09 보고; 원본 미보존) | 체크박스 | 미확인 | 선택하고 제출한 사례만 | 미확인 | 미확인 | K_S; 기존 조사 정의; 독립 확인 전 |
| 금지 표현 삭제 확인 · 제출 확인 팝업(12/09 보고; 원본 미보존) | 체크박스 | 미확인 | 선택하고 제출한 사례만 | 미확인 | 미확인 | K_S; 기존 조사 정의; 독립 확인 전 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 보고상 확인란 2개 및 제출; 세부 라벨·조건 원본 미보존 | R04_이전 |

폼 공백: 12/09 보고에 확인란 2개; 정확한 필드/원본 미보존

### KMONG-P07-FORM · 신규 입력 폼(연결 미확인)

[R03 KMONG-P07-FORM](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p07) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 모집 형태 · R05 화면 기록에서 확인 가능한 규격만 | 선택 | 필수 표시 | 개인레슨 관측; 전체 선택·복수 여부 미확인 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 서비스 설명 · R05 화면 기록에서 확인 가능한 규격만 | 서식 편집기 | 필수 표시 | 최소 100자, 20,000자 카운터 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 메인 이미지 · R05 화면 기록에서 확인 가능한 규격만 | 복수 파일 입력 | 필수 표시 | 1~4장 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 상세 이미지 · R05 화면 기록에서 확인 가능한 규격만 | 복수 파일 입력 | 선택 표시 | 최대 9장 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 서비스 제공 절차 · R05 화면 기록에서 확인 가능한 규격만 | 서식 편집기 | 필수 표시 | 최소 50자, 20,000자 카운터 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 의뢰인 준비사항 · R05 화면 기록에서 확인 가능한 규격만 | 서식 편집기 | 필수 표시 | 최소 50자, 20,000자 카운터 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 진행 방식·지역 · R05 화면 기록에서 확인 가능한 규격만 | 선택 및 텍스트 | 지역 필수 표시 | 오프라인 지역/상세 지역/상세 주소 표시; 온라인 미팅 장소 필수 미확인 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 기본 가격 및 추가 가격 · R05 화면 기록에서 확인 가능한 규격만 | 텍스트/숫자/드롭다운·옵션 | 기본 가격 필수 표시 | 공통 입력 구역 확인, 신규 조건의 정확한 범위 미확인 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 검색 키워드·FAQ·작업 전 요청사항 · R05 화면 기록에서 확인 가능한 규격만 | 목록/추가 항목 | 기본 선택 | 요청 질문·답변유형·답변 필수 설정 표시; 하위 규격 미확인 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |
| 추가 정보 · R05 화면 기록에서 확인 가능한 규격만 | 접힌 영역 | 미확인 | 실제 하위 필드·규격 신규 조건에서 미확인 | 미확인 | 미확인 | K_V; R05 영상 3-1 화면 보고; 신규 세션과 연속성·기존 편집과 규격 동일성 및 전송 키 미확인 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| KMONG-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01) |
| KMONG-P01.1 · 계정 메뉴 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p01-1) |
| KMONG-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p02) |
| KMONG-P03 · 전문가 관리 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p03) |
| KMONG-P04 · 전문가 인증 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p04) |
| KMONG-P06 · 내 서비스 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06) |
| KMONG-P06.1 · 상태별 목록 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-1) |
| KMONG-P06.2 · 제출 취소 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-2) |
| KMONG-P06.3 · 더보기 메뉴 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P06.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-3) |
| KMONG-P06.4 · 삭제 확인 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P06.4](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p06-4) |
| KMONG-P08.6 · 임시저장 안내 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P08.6](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-6) |
| KMONG-P08.8 · 제출 결과·오류 안내 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P08.8](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p08-8) |
| KMONG-P09 · 공개 서비스 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 KMONG-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#kmong-p09) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/kmong.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_크몽_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/kmong-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 전문가 계정, 로그인 상태","등록물 상태":"보컬 레슨 서비스 3건 모두 승인 전(TEMP)","카테고리":"취미 레슨 &gt; 보컬·랩 레슨 &gt; 보컬 레슨(ID 15/1507/150701)","관측일":"영상 12/10, HTML·DOM 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/1-1_전문가_인증_진입_초기본.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/1-2_전문가_인증_진입과_항목_안내.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/1-3-1_프로필_관리_진입과_활동_지역.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/1-3-2_프로필_총_경력과_학력.mp4) / [6](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/1-3-3_프로필_소개와_상세_경력.mp4) / [7](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/2-1-1_내_서비스_목록과_기존_상품_편집.mp4) / [8](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/크몽/2-1-2_신규_서비스_등록_폼_진입.mp4) |
| R05_기술 | 12/11 로그인된 보컬 레슨 편집 화면에서 Elements와 접근성 트리를 확인했다. 신규 등록의 제목·카테고리와 선택 전후 화면은 12/10 촬영본을 대조했다. 아래 입력 방식과 필수 표시는 화면에서 보인 규격이며, 확인한 HTML 속성은 별도로 명시한다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_재입력 | R04 기존 랩 레슨 TEMP; R05 보컬 레슨 TEMP, 다른 카테고리; 요청 원문/행동 로그 임시 폴더; 영상·원문 직접 재판독 전 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_크몽_임시저장본_재입력_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) |
| K_A | 로그인 전문가·기존 랩 TEMP, 제출 없음. 00:00~01:41; 보고서의 영상 구간과 실행 기록. 이번 MP4 직접 재생 아님. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) |
| K_B | 로그인 판매자·기존 랩 TEMP(15/1507/150702). 00:00~03:18, 쓰기 3건 200; 보고서 및 연결 캡처. 원시 요청/응답 직접 미열람. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| K_M | 동일 랩 TEMP; 서버 제공 validation·extraData와 모듈 구조; 메타 수치 보고; 경계값 실제 서버 거부 미시험. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| K_S | 기존 랩 TEMP의 제출 200→WAITING, 후속 요청 시험 차단·오류창, 취소 200→TEMP; 원문·팝업 캡처 미보존/접근 제한. 신규 생성·심사 승인 아님. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |
| K_J | 12/09 내려받은 JS 정적 분석; 삭제 후보 경로 발견 보고. 실제 클릭/DELETE/응답 아님; 정확 URL 가림, JS 원본 미열람. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L245-L249) |
| K_V | 12/10 영상 1-1~3-2, 보컬 레슨. 신규 진입 및 기존 편집 관측 구분.; 영상 기록·색인 활용. R05 영상 10개 Git tree 확인, 2-1-2 MP4 데이터 조회 성공; 직접 프레임 판독 미수행. 신규 URL·2-2→3-1 연속성·ID 생성 미확인. | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| K_N1 | 12/11 로그인 전문가·기존 TEMP 3건; GET 6건 200; 한도·상태 개수, 목록 항목 API 및 상태별 쿼리는 미관측. | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| K_N2 | 12/11 기존 보컬 TEMP(15/1507/150701); GET 6건 200; draft/status/authentication/categories/forbidden-keywords/places. 가림 구조 기록, 원문 미보존. | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| K_V2 | 기존 보컬 TEMP의 validation 및 영상·DOM 기록; 신규 규격에 전부 일반화하지 않음; 서버 거부 미관측. | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| K_Q | 3-2 00:00.5 기존 보컬 편집 URL·온라인 전환·패키지 OFF 확인; R03의 기존 원본 재판독 기록. 별도 플랫폼 실행 아님. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) |
| K_Q2 | 12/09 Playwright 기존 초안 입력, 저장·심사 차단; 관측된 화면 입력에 한정, 도구 검증값/계획은 근거 제외. | [1](https://github.com/ik-e/chaja-you/blob/a6109d0eba46df212da49f6fcce46441233301ca/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md#L73-L91) |
| K_D0 | 기존 조사 자료 자체 대조; 삭제 미관측. JS 정적 조건은 실제 동작과 구분. | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) |
| K_H1 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) |
| K_L1 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) |
| K_E1 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) |
| K_E2 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) |
| K_E3 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) |
| K_E4 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| K_E5 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/02_basic_title_changed.png) |
| K_E6 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/06b_tempsaved_toast_videoframe.png) |
| K_E7 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) |
| K_E8 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) |
| K_E9 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) |
| K_E10 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) |
| K_E11 | 12/11 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) |
| K_E12 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/01_editor_before.png) |
| K_E13 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/03_price_changed.png) |
| K_E14 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/05_review_before_tempsave.png) |
| K_E15 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/06_tempsaved_toast.png) |
| K_E16 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/08_restore_values.png) |
| K_E17 | 12/10 로그인 전문가, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/09_restore_verified.png) |
| K_E18 | 12/11 로그인 판매자, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/02_title_reentered.png) |
| K_E19 | 12/11 로그인 판매자, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/05_price_text.png) |
| K_E20 | 12/11 로그인 판매자, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/11_additional_timetable.png) |
| K_E21 | 12/11 로그인 판매자, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/12_tempsaved.png) |
| K_L2 | 12/11 로그인 판매자, 기존 랩 TEMP 사례; 미확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/13_result_mygigs.png) |

## 미확인 및 검증 범위

- 신규 생성부터 접수/공개까지 요청 결과별 전체 경로
- 판매 중 수정·재심사·삭제와 판매 중지/제출 취소 구분
- 다른 레슨 분류 규격, 모집 형태 단일/복수, 추가 옵션 활성 조건
- 제출 확인란 2개 세부, 실제 서버 거부 및 원시 요청 보존
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
