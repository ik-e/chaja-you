# 프람피 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](prompie.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json).

분야 연결·커리큘럼·가격 행·프로필은 서로 다른 자원. 최종 레슨 등록 대상 결정 필요.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
PROMPIE_P01["P01 대표 홈<br/>https://prompie.com/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 관측 상태 미확인"]
PROMPIE_P01_1["P01.1 사이드 메뉴<br/>부모 홈 URL 미확인<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
PROMPIE_P03["P03 최초 전문가 준비 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
PROMPIE_P04["P04 전문가 프로필<br/>https://prompie.com/partners/profile/me/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P05["P05 기본 정보<br/>https://prompie.com/partners/profile/me/basic/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P06["P06 프로필 제목<br/>https://prompie.com/partners/profile/me/basic/title/<br/>관측: 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
PROMPIE_P07["P07 기본 정보 하위 폼 — 활동명<br/>/partners/profile/me/basic/name/ (경로 묶음 보고)<br/>관측: 관측 상태 미확인"]
PROMPIE_P08["P08 기본 정보 하위 폼 — 주소<br/>/partners/profile/me/basic/address/ (경로 묶음 보고)<br/>관측: 관측 상태 미확인"]
PROMPIE_P09["P09 기본 정보 하위 폼 — 가격 정보<br/>/partners/profile/me/basic/price/ (경로 묶음 보고)<br/>관측: 관측 상태 미확인"]
PROMPIE_P10["P10 기본 정보 하위 폼 — 연령대<br/>/partners/profile/me/basic/age/ (경로 묶음 보고)<br/>관측: 관측 상태 미확인"]
PROMPIE_P11["P11 기본 정보 하위 폼 — 사진<br/>/partners/profile/me/basic/picture/ (경로 묶음 보고)<br/>관측: 관측 상태 미확인"]
PROMPIE_P12["P12 위치 및 이동<br/>https://prompie.com/partners/profile/me/location/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P13["P13 전문가 소개<br/>https://prompie.com/partners/profile/me/description/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P14["P14 이력<br/>https://prompie.com/partners/profile/me/career/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P14_1["P14.1 이력 추가·수정 양식<br/>부모 P14<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P15["P15 제공 레슨 분야<br/>https://prompie.com/partners/profile/me/services/<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P15_1["P15.1 하위 분야 체크 목록<br/>부모 P15<br/>관측: 로그인(보고) / 기존 보컬·랩 분야"]
PROMPIE_P16["P16 레슨 소개<br/>https://prompie.com/partners/profile/me/service-intro/?service_code=… (보고)<br/>관측: 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
PROMPIE_P17["P17 커리큘럼 수정<br/>lesson/{id}/ 상대경로(보고)<br/>관측: 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
PROMPIE_P18["P18 신규 커리큘럼 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
PROMPIE_P19["P19 레슨 비용<br/>https://prompie.com/partners/profile/me/lesson-price/<br/>관측: 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
PROMPIE_P19_1["P19.1 시간별 가격 행<br/>부모 P19<br/>관측: 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
PROMPIE_P19_2["P19.2 저장 확인 안내 후보<br/>부모 P19<br/>관측: 로그인(보고) / 기존 랩 레슨 커리큘럼 가격 행"]
PROMPIE_P19_3["P19.3 커리큘럼 삭제 확인 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
PROMPIE_P20["P20 FAQ<br/>https://prompie.com/partners/profile/me/faq/<br/>관측: 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
PROMPIE_P21["P21 포트폴리오<br/>https://prompie.com/partners/profile/me/portfolio/<br/>관측: 관측 상태 미확인"]
PROMPIE_P22["P22 링크 및 리뷰<br/>https://prompie.com/partners/profile/me/link-review/<br/>관측: 로그인(보고) / 기존 프로필/랩 레슨 커리큘럼"]
PROMPIE_P23["P23 공개 프로필<br/>https://prompie.com/partners/profile/detail/{id}/<br/>관측: 공개 프로필, 기존 랩 레슨"]
PROMPIE_P04 -.->|"R/U · 기존 프로필<br/>기존 전문가<br/>기본 정보 선택"| PROMPIE_P05
PROMPIE_P05 -.->|"U · 기존 프로필 제목<br/>기존 전문가<br/>제목 편집 선택"| PROMPIE_P06
PROMPIE_P04 -.->|"R/U · 위치·이동<br/>기존 전문가<br/>위치 및 이동 선택"| PROMPIE_P12
PROMPIE_P04 -.->|"R/U · 전문가 소개<br/>기존 전문가<br/>전문가 소개 선택"| PROMPIE_P13
PROMPIE_P04 -.->|"R/U · 이력<br/>기존 전문가<br/>이력 선택"| PROMPIE_P14
PROMPIE_P14 -.->|"U · 이력<br/>기존 전문가<br/>추가/수정 양식 접근"| PROMPIE_P14_1
PROMPIE_P04 -.->|"R/C/D · 제공 분야 연결<br/>기존 전문가<br/>제공 레슨 분야 선택"| PROMPIE_P15
PROMPIE_P15 -.->|"C/D · 제공 분야 연결<br/>상위 음악 선택<br/>음악 분류 선택"| PROMPIE_P15_1
PROMPIE_P04 -.->|"R/U · 레슨 소개·기존 커리큘럼<br/>기존 전문가<br/>레슨 소개 선택"| PROMPIE_P16
PROMPIE_P16 -.->|"U/R · 기존 커리큘럼<br/>기존 분야<br/>커리큘럼 편집 진입"| PROMPIE_P17
PROMPIE_P04 -.->|"R/U · 기존 레슨 비용<br/>기존 전문가<br/>레슨 비용 선택"| PROMPIE_P19
PROMPIE_P19 -.->|"U · 기존 가격 행<br/>P01/P02/P03 기존 값<br/>가격 편집·시간/비용 입력"| PROMPIE_P19_1
PROMPIE_P19_1 -.->|"U · 기존 가격 행<br/>가격 변경<br/>저장"| PROMPIE_P19_2
PROMPIE_P04 -.->|"R/U · FAQ<br/>기존 전문가<br/>FAQ 선택·답변 저장"| PROMPIE_P20
PROMPIE_P04 -.->|"R · 공개 프로필<br/>기존 전문가<br/>공개 프로필 확인"| PROMPIE_P23
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| PROMPIE-P01 · 대표 홈 | 페이지 | https://prompie.com/ (R03 비고/관측 여부는 근거 참조) [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 대표 홈 출발 전이 미확인 · [R03 PROMPIE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01) |
| PROMPIE-P01.1 · 사이드 메뉴 | 메뉴 / PROMPIE-P01 | 부모 홈 URL 미확인 [X] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 내 프로필 수정 진입 색인 · [R03 PROMPIE-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1) |
| PROMPIE-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 로그인 및 복귀 미확인 · [R03 PROMPIE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02) |
| PROMPIE-P03 · 최초 전문가 준비 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 최초 전문가 준비→관리 미확인 · [R03 PROMPIE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03) |
| PROMPIE-P04 · 전문가 프로필 | 페이지 | https://prompie.com/partners/profile/me/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 기존 관리 메뉴 접근 보고, C/D 실제 실행 미확인 · [R03 PROMPIE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) |
| PROMPIE-P05 · 기본 정보 | 페이지 | https://prompie.com/partners/profile/me/basic/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 기본 정보·개별 링크 기록; 각 하위 폼 전수 미확인 · [R03 PROMPIE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) |
| PROMPIE-P06 · 프로필 제목 | 페이지 | https://prompie.com/partners/profile/me/basic/title/ [△] | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 전체 완료 미확인; 등록물: 기존 프로필/랩 레슨 커리큘럼; 기타: 제목·FAQ 같은값, 비용 화면 관찰 | △ — 제목 변경/확인 보고, P02/P03 공개 값 비교 · [R03 PROMPIE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06) |
| PROMPIE-P07 · 기본 정보 하위 폼 — 활동명 | 별도 페이지 후보 | /partners/profile/me/basic/name/ (경로 묶음 보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/basic/{name\|address\|price\|age\|picture}/ (경로 묶음) | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 활동명 개별 폼·저장 미확인 · [R03 PROMPIE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07) |
| PROMPIE-P08 · 기본 정보 하위 폼 — 주소 | 별도 페이지 후보 | /partners/profile/me/basic/address/ (경로 묶음 보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/basic/{name\|address\|price\|age\|picture}/ (경로 묶음) | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 주소 개별 폼·저장 미확인 · [R03 PROMPIE-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08) |
| PROMPIE-P09 · 기본 정보 하위 폼 — 가격 정보 | 별도 페이지 후보 | /partners/profile/me/basic/price/ (경로 묶음 보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/basic/{name\|address\|price\|age\|picture}/ (경로 묶음) | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 기본 가격 정보 폼·저장 미확인; 레슨 비용 P19와 구분 · [R03 PROMPIE-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09) |
| PROMPIE-P10 · 기본 정보 하위 폼 — 연령대 | 별도 페이지 후보 | /partners/profile/me/basic/age/ (경로 묶음 보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/basic/{name\|address\|price\|age\|picture}/ (경로 묶음) | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 연령대 개별 폼·저장 미확인 · [R03 PROMPIE-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10) |
| PROMPIE-P11 · 기본 정보 하위 폼 — 사진 | 별도 페이지 후보 | /partners/profile/me/basic/picture/ (경로 묶음 보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/basic/{name\|address\|price\|age\|picture}/ (경로 묶음) | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 사진 개별 폼·저장 미확인 · [R03 PROMPIE-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11) |
| PROMPIE-P12 · 위치 및 이동 | 페이지 | https://prompie.com/partners/profile/me/location/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 위치·이동 폼 기록, 저장 미확인 · [R03 PROMPIE-P12](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12) |
| PROMPIE-P13 · 전문가 소개 | 페이지 | https://prompie.com/partners/profile/me/description/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 소개 폼 기록, 저장 미확인 · [R03 PROMPIE-P13](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13) |
| PROMPIE-P14 · 이력 | 페이지 | https://prompie.com/partners/profile/me/career/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 이력 목록·추가 진입 기록, 저장 미확인 · [R03 PROMPIE-P14](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14) |
| PROMPIE-P14.1 · 이력 추가·수정 양식 | 화면 후보 / PROMPIE-P14 | 부모 P14 [△] / 기존 보고: https://prompie.com/partners/profile/me/career/ | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 이력 양식 보고, 저장·목록 복귀 결과 미확인 · [R03 PROMPIE-P14.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1) |
| PROMPIE-P15 · 제공 레슨 분야 | 페이지 | https://prompie.com/partners/profile/me/services/ [△] | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 음악→하위 분야 GET 기록, 연결 추가/해제 저장 미확인 · [R03 PROMPIE-P15](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) |
| PROMPIE-P15.1 · 하위 분야 체크 목록 | 영역 / PROMPIE-P15 | 부모 P15 [△] / 기존 보고: https://prompie.com/partners/profile/me/services/ | 로그인: 로그인(보고); 계정: 기존 전문가 계정; 준비: 기존 등록 계정, 세부 인증·프로필 완료 미확인; 등록물: 기존 보컬·랩 분야; 기타: 기존 분야 체크; 신규 저장 미확인 | △ — 기존 체크 목록 기록, 상위 P15 저장 참조 · [R03 PROMPIE-P15.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) |
| PROMPIE-P16 · 레슨 소개 | 페이지 | https://prompie.com/partners/profile/me/service-intro/?service_code=… (보고) [△] / 기존 보고: https://prompie.com/partners/profile/me/service-intro/?service_code=… | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 전체 완료 미확인; 등록물: 기존 프로필/랩 레슨 커리큘럼; 기타: 제목·FAQ 같은값, 비용 화면 관찰 | △ — 기존 커리큘럼 수정 진입 보고, 신규 추가/삭제 미확인 · [R03 PROMPIE-P16](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) |
| PROMPIE-P17 · 커리큘럼 수정 | 페이지 | lesson/{id}/ 상대경로(보고) [△] / 기존 보고: 보고의 상대 경로 lesson/{id}/; 정확한 전체 URL 재확인 | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 전체 완료 미확인; 등록물: 기존 프로필/랩 레슨 커리큘럼; 기타: 제목·FAQ 같은값, 비용 화면 관찰 | △ — P04 기존 값 폼, 실제 수정 저장·재조회 미확인 · [R03 PROMPIE-P17](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17) |
| PROMPIE-P18 · 신규 커리큘럼 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — P01 새 커리큘럼 추가 버튼만, 신규 생성 화면 미확인 · [R03 PROMPIE-P18](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18) |
| PROMPIE-P19 · 레슨 비용 | 페이지 | https://prompie.com/partners/profile/me/lesson-price/ [△] | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 개별 상태 미확인; 등록물: 기존 랩 레슨 커리큘럼 가격 행; 기타: 레슨 비용 변경 사례 | △ — P01/P02/P03 기존 가격행 70,000→65,000 공개 표시; C/D 행 실행 미확인 · [R03 PROMPIE-P19](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) |
| PROMPIE-P19.1 · 시간별 가격 행 | 영역 / PROMPIE-P19 | 부모 P19 [△] / 기존 보고: https://prompie.com/partners/profile/me/lesson-price/ | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 개별 상태 미확인; 등록물: 기존 랩 레슨 커리큘럼 가격 행; 기타: 레슨 비용 변경 사례 | △ — P01 기존 행과 +/- 버튼, 상위 P19 저장 참조 · [R03 PROMPIE-P19.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) |
| PROMPIE-P19.2 · 저장 확인 안내 후보 | 화면 후보 / PROMPIE-P19 | 부모 P19 [△] | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 개별 상태 미확인; 등록물: 기존 랩 레슨 커리큘럼 가격 행; 기타: 레슨 비용 변경 사례 | △ — 저장 확인 안내 보고 및 공개 표시 비교; 실제 확인창 원본 미열람 · [R03 PROMPIE-P19.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2) |
| PROMPIE-P19.3 · 커리큘럼 삭제 확인 후보 | 화면 후보 / PROMPIE-P19 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — P01 삭제 버튼만, 확인 화면/삭제 결과 미관측 · [R03 PROMPIE-P19.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3) |
| PROMPIE-P20 · FAQ | 페이지 | https://prompie.com/partners/profile/me/faq/ [△] | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 전체 완료 미확인; 등록물: 기존 프로필/랩 레슨 커리큘럼; 기타: 제목·FAQ 같은값, 비용 화면 관찰 | △ — FAQ 같은 값 재저장 보고, 실제 변경값 인과관계 미확인 · [R03 PROMPIE-P20](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20) |
| PROMPIE-P21 · 포트폴리오 | 페이지 | https://prompie.com/partners/profile/me/portfolio/ [△] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 관리 화면 경로 및 공개 포트폴리오 표시와 별개, 저장/관리 전이 미확인 · [R03 PROMPIE-P21](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21) |
| PROMPIE-P22 · 링크 및 리뷰 | 페이지 | https://prompie.com/partners/profile/me/link-review/ [△] | 로그인: 로그인(보고); 계정: 기존 지정 전문가; 준비: 인증·프로필 전체 완료 미확인; 등록물: 기존 프로필/랩 레슨 커리큘럼; 기타: 제목·FAQ 같은값, 비용 화면 관찰 | △ — 링크/리뷰 경로 기록, 저장 허용 조건 미확인 · [R03 PROMPIE-P22](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22) |
| PROMPIE-P23 · 공개 프로필 | 페이지 | https://prompie.com/partners/profile/detail/{id}/ [△] | 로그인: 로그인 세션에서 조회(보고); 비로그인 미확인; 계정: 대상: 기존 전문가; 방문자 계정 미확인; 준비: 대상 본인인증·안전전문가·안전결제 가능 표시; 등록물: 공개 프로필, 기존 랩 레슨; 기타: 대상 인증 표시 직접 확인; 최초 준비 경로 미확인 | △ — P02/P03 공개 제목·가격 비교; 신규 반영 및 비로그인 조회 미확인 · [R03 PROMPIE-P23](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | PROMPIE-P01 | 로그인 | 미확인(사용자 또는 플랫폼) · 내 프로필 관리 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 홈부터 연속 전이 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 계정 | PROMPIE-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 최초 전문가 | PROMPIE-P03 | 신규 계정 | 미확인(사용자 또는 플랫폼) · 최초 준비 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 전이 및 필수 조건 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 제공 분야 연결 | PROMPIE-P04 | 기존 전문가 | 사용자 · 제공 레슨 분야 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P15 · 분야 관리 화면 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 제공 분야 연결 | PROMPIE-P15 | 상위 음악 선택 | 사용자 · 음악 분류 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P15.1 · 하위 36개 GET 200 및 체크 목록 보고; 연결 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 일반 하위 분야 | PROMPIE-P15.1 | 기존 전문가 | 미확인(사용자 또는 플랫폼) · 체크 추가/해제 및 저장 동작 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 연결/해제 영속 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 신규 커리큘럼 | PROMPIE-P19 | 기존 전문가 | 사용자 · 새 커리큘럼 추가 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 신규 화면·저장 미관측 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 신규/기존 가격 행 | PROMPIE-P19.1 | 기존 커리큘럼 | 사용자 · +/- 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실행·영속 추가/삭제 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 기존 프로필 | PROMPIE-P04 | 기존 전문가 | 사용자 · 기본 정보 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P05 · 기본 정보와 개별 링크 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 위치·이동 | PROMPIE-P04 | 기존 전문가 | 사용자 · 위치 및 이동 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P12 · 폼 표시; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 전문가 소개 | PROMPIE-P04 | 기존 전문가 | 사용자 · 전문가 소개 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P13 · 폼 표시; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 이력 | PROMPIE-P04 | 기존 전문가 | 사용자 · 이력 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P14 · 이력 목록 및 추가 진입 기록 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 제공 분야 연결 | PROMPIE-P04 | 기존 전문가 | 사용자 · 제공 레슨 분야 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P15 · 분야 관리 화면 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 레슨 소개·기존 커리큘럼 | PROMPIE-P04 | 기존 전문가 | 사용자 · 레슨 소개 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P16 · 서비스별 화면 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 커리큘럼 | PROMPIE-P16 | 기존 분야 | 사용자 · 커리큘럼 편집 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P17 · 기존 값 폼 기록; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 레슨 비용 | PROMPIE-P04 | 기존 전문가 | 사용자 · 레슨 비용 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P19 · 기존 커리큘럼 및 가격 행 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| FAQ | PROMPIE-P04 | 기존 전문가 | 사용자 · FAQ 선택·답변 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P20 · 같은 값 저장 및 표시 보고; 변경 인과 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 공개 프로필 | PROMPIE-P04 | 기존 전문가 | 사용자 · 공개 프로필 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P23 · 제목·가격·FAQ 공개 표시; 비로그인 확인 미완 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 기존 프로필 | PROMPIE-P04 | 기존 전문가 | 사용자 · 기본 정보 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P05 · 기본 정보와 개별 링크 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 프로필 제목 | PROMPIE-P05 | 기존 전문가 | 사용자 · 제목 편집 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P06 · 제목 입력 페이지 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 제목 | PROMPIE-P06 | R04 기존 값 | 사용자 · 제목 입력 후 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 저장 및 공개 표시 보고; 직후 정확 화면 재확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 위치·이동 | PROMPIE-P04 | 기존 전문가 | 사용자 · 위치 및 이동 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P12 · 폼 표시; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 전문가 소개 | PROMPIE-P04 | 기존 전문가 | 사용자 · 전문가 소개 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P13 · 폼 표시; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 이력 | PROMPIE-P04 | 기존 전문가 | 사용자 · 이력 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P14 · 이력 목록 및 추가 진입 기록 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 이력 | PROMPIE-P14 | 기존 전문가 | 사용자 · 추가/수정 양식 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P14.1 · 저장·복귀 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 레슨 소개·기존 커리큘럼 | PROMPIE-P04 | 기존 전문가 | 사용자 · 레슨 소개 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P16 · 서비스별 화면 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 커리큘럼 | PROMPIE-P16 | 기존 분야 | 사용자 · 커리큘럼 편집 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P17 · 기존 값 폼 기록; 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 레슨 비용 | PROMPIE-P04 | 기존 전문가 | 사용자 · 레슨 비용 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P19 · 기존 커리큘럼 및 가격 행 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 가격 행 | PROMPIE-P19 | P01/P02/P03 기존 값 | 사용자 · 가격 편집·시간/비용 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P19.1 · 70,000→65,000 공개 표시 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 가격 행 | PROMPIE-P19.1 | 가격 변경 | 사용자 · 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P19.2 · 저장 확인 안내 보고; 실제 확인창 원본 미열람 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| FAQ | PROMPIE-P04 | 기존 전문가 | 사용자 · FAQ 선택·답변 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P20 · 같은 값 저장 및 표시 보고; 변경 인과 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 제공 분야 연결 | PROMPIE-P04 | 기존 전문가 | 사용자 · 제공 레슨 분야 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P15 · 분야 관리 화면 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 제공 분야 연결 | PROMPIE-P15 | 상위 음악 선택 | 사용자 · 음악 분류 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | PROMPIE-P15.1 · 하위 36개 GET 200 및 체크 목록 보고; 연결 저장 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 일반 하위 분야 | PROMPIE-P15.1 | 기존 전문가 | 미확인(사용자 또는 플랫폼) · 체크 추가/해제 및 저장 동작 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 연결/해제 영속 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 신규/기존 가격 행 | PROMPIE-P19.1 | 기존 커리큘럼 | 사용자 · +/- 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실행·영속 추가/삭제 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| 기존 커리큘럼 | PROMPIE-P19 | 기존 전문가 | 사용자 · 삭제 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 확인창·삭제 결과 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 제공 분야 추가 / 커리큘럼 추가 / 가격 행 추가(서로 다른 대상) | 기존 선택/기존 커리큘럼 폼 관측; 신규 연결/생성 결과 미관측 | 요청한 각 자원이 신규 생성된 뒤 재조회에서 확인 | {"경로":"부분","입력":"부분","근거":"부분","남은공백":"신규 연결/커리큘럼/가격 행 버튼·폼 일부, 실제 생성 미관측","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 등록 대상 정의 합의 전; 신규 등록 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| U · 기존 프로필 제목·FAQ 답변·레슨 비용 | 제목/FAQ 동일값 저장; 비용 변경·복원은 이전 별도 관측 | 같은 자원의 요청값 재조회 일치 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"제목/FAQ/가격 관측, 전체 구역과 커리큘럼 입력 불충분","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 관측 구역 한정, 신규 커리큘럼이나 다른 구역 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| D · 분야/커리큘럼/가격 행 | 삭제·행 제거 제어 표시만 확인; 실제 제거 및 재조회 부재 미관측 | 요청 대상의 삭제 후 재조회 부재 | {"경로":"부분","입력":"해당 없음 후보","근거":"부분","남은공백":"버튼만, 제거 대상과 결과 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 삭제 전체 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| R · 관리·공개 프로필 | 제목·FAQ·수강료 공개 확인 보고 | 요청 대상과 관리/공개 상태 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"프로필 목록·공개 값 확인 보고, 전체 대상/조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 전체 세부 자원 및 오류 분기 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### PROMPIE-P05 · 기본 정보

[R03 PROMPIE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)


**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 각 항목 별도 하위 페이지 basic/{title\|name\|address\|price\|age\|picture}/; 제목 외 상세 폼 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술 |

### PROMPIE-P06 · 프로필 제목

[R03 PROMPIE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p06) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 제목 · 프로필 제목 | 문자열 | 미확인 | 최대 30자 | 미확인 | 미확인 | R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P07 · 기본 정보 하위 폼 — 활동명

[R03 PROMPIE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p07) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 활동명 · 기본 정보 하위 폼 | 문자열 | 미확인 | 상세 규격 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 세부 페이지별 분리·전체 폼 재확인

### PROMPIE-P08 · 기본 정보 하위 폼 — 주소

[R03 PROMPIE-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p08) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 주소 · 기본 정보 하위 폼 | 주소 | 미확인 | 읍면동까지 표시 안내 | 미확인 | 미확인 | R04_재입력, R05_영상; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 세부 페이지별 분리·전체 폼 재확인

### PROMPIE-P09 · 기본 정보 하위 폼 — 가격 정보

[R03 PROMPIE-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p09) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 제안 가격 공개 · 기본 정보 하위 폼 | 선택 | 미확인 | 선택 조건 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 세부 페이지별 분리·전체 폼 재확인

### PROMPIE-P10 · 기본 정보 하위 폼 — 연령대

[R03 PROMPIE-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p10) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 연령대 공개 · 기본 정보 하위 폼 | 선택 | 미확인 | 선택 조건 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 세부 페이지별 분리·전체 폼 재확인

### PROMPIE-P11 · 기본 정보 하위 폼 — 사진

[R03 PROMPIE-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p11) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 프로필 사진 · 기본 정보 하위 폼 | 파일 | 미확인 | 파일 규격 미확인 | 미확인 | 미확인 | R04_재입력, R05_영상; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 세부 페이지별 분리·전체 폼 재확인

### PROMPIE-P12 · 위치 및 이동

[R03 PROMPIE-P12](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p12) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 진행 방식 · 위치 및 이동 | 복수 선택 | 미확인 | 의뢰인 위치 이동/전문가 위치 방문/온라인 화상 | 미확인 | travel_option | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 이동 거리 · 위치 및 이동 | 선택 | 미확인 | 5/10/25km/전국 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 지역 · 위치 및 이동 | 주소 | 미확인 | 상세 규격 미확인 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P13 · 전문가 소개

[R03 PROMPIE-P13](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p13) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 소개 · 전문가 소개 | 문자열 | HTML required | 50~10,000자 안내(R05); 길이 속성 없음 | textarea name=text (해당 화면의 보고) | 실제 저장 요청 미확인; HTML 폼 관찰과 구분 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P14.1 · 이력 추가·수정 양식

[R03 PROMPIE-P14.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 학력 · 이력 | 목록 | 미확인 | 상세 폼 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 교육 이수 · 이력 | 목록 | 미확인 | 상세 폼 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 경력/레슨지도 내용 · 이력 | 문자열 | 필수 표시 | 길이 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 시작 연월 · 이력 | 선택 | 미확인 | 범위 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 종료 연월 · 이력 | 선택 | 미확인 | 범위 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 종료일 없음 · 이력 | 체크 | 미확인 | 종료 연월 제어 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 상세설명 · 이력 | 문자열 | 미확인 | 최대 200자 안내 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P15 · 제공 레슨 분야

[R03 PROMPIE-P15](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 상위 카테고리 · 제공 레슨 분야 | 선택 | 미확인 | 외국어·스포츠·댄스·음악·예술·요리·실무교육·교과목 | select id=category_2 (R05 기록) | 실제 선택 시 GET 하위 목록; 저장 요청 키 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 카테고리 선택에 따라 하위 목록 응답/체크박스 표시 | R04_이전, R04_재입력, R05_영상, R05_기술 |
| R05 GET /partners/service/레슨/음악/ 200 보고, 음악 하위 36개(보컬-레슨 코드); 전체 선택값은 원문 미보존 | R04_이전, R04_재입력, R05_영상, R05_기술 |

폼 공백: 신규 연결 저장

### PROMPIE-P15.1 · 하위 분야 체크 목록

[R03 PROMPIE-P15.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p15-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 하위 레슨 · 제공 레슨 분야 | 복수 선택 | 미확인 | 음악 36개 응답, 보컬-레슨 코드; 전체 선택지·최대 개수 미확인 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 카테고리 선택에 따라 하위 목록 응답/체크박스 표시 | R04_이전, R04_재입력, R05_영상, R05_기술 |
| R05 GET /partners/service/레슨/음악/ 200 보고, 음악 하위 36개(보컬-레슨 코드); 전체 선택값은 원문 미보존 | R04_이전, R04_재입력, R05_영상, R05_기술 |

폼 공백: 신규 연결 저장

### PROMPIE-P16 · 레슨 소개

[R03 PROMPIE-P16](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p16) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 레슨 소개 · 레슨 소개 | 문자열 | HTML required 보고 | 50~10,000자 안내(R04) | textarea name=text (해당 화면의 보고) | 실제 저장 요청 미확인; HTML 폼 관찰과 구분 | R04_이전, R04_재입력, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P17 · 커리큘럼 수정

[R03 PROMPIE-P17](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p17) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 커리큘럼 제목 · 커리큘럼 수정 | 문자열 | 미확인 | 관측값 10자, 한도 미확인 | 미확인 | title | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 목적 · 커리큘럼 수정 | 문자열 | 미확인 | 자유 문장 | 미확인 | purpose | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 수준 · 커리큘럼 수정 | 문자열 | 미확인 | 자유 문장 | 미확인 | level | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 장소 · 커리큘럼 수정 | 문자열 | 미확인 | 자유 문장 | 미확인 | location | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 기간/횟수 · 커리큘럼 수정 | 문자열 | 미확인 | 자유 문장 | 미확인 | period | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 인원 · 커리큘럼 수정 | 단일 선택 | 미확인 | 개인/소그룹 2~4/대그룹 5명 이상 | 미확인 | type | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 1회 시간 · 커리큘럼 수정 | 선택 | 미확인 | 15,30,45,60,90,120,150,180,240,300분 | 미확인 | time_select | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 1회 비용 · 커리큘럼 수정 | 숫자 | 미확인 | 원 단위; 시간당 환산 표시 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 레슨 설명 · 커리큘럼 수정 | 본문 | 미확인 | 한도 미확인 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 단계별 제목 · 커리큘럼 수정 | 문자열 반복 | 미확인 | 3개 쌍 관측 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 단계별 설명 · 커리큘럼 수정 | 본문 반복 | 미확인 | 3개 쌍 관측 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

폼 공백: 17개 입력칸 보고와 위 명시 항목의 물리 칸 수 차이, 추가/삭제 반복 조건, 실제 생성/저장

### PROMPIE-P19 · 레슨 비용

[R03 PROMPIE-P19](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 커리큘럼 타이틀 · 레슨 비용 | 문자열 | 미확인 | 최대 10자 DOM 보고 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 참고 사항 · 레슨 비용 | 문자열 | 미확인 | 최대 500자 DOM 보고 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 커리큘럼 1개에 시간별 가격 행 여러 개 가능 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| 가격 행 추가·삭제 및 새 커리큘럼 추가 컨트롤 표시 확인; 해당 버튼 실행 및 생성/제거 결과 미관측 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### PROMPIE-P19.1 · 시간별 가격 행

[R03 PROMPIE-P19.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 1회당 수업시간 · 레슨 비용 | 선택 | 미확인 | 15,30,45,60,90,120,150,180,240,300분 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 1회당 레슨비용 · 레슨 비용 | 금액 문자열 | 미확인 | 최대 10자; 쉼표 자동 | 미확인 | 미확인 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 커리큘럼 1개에 시간별 가격 행 여러 개 가능 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독 |
| 가격 행 추가·삭제 및 새 커리큘럼 추가 컨트롤 표시 확인; 해당 버튼 실행 및 생성/제거 결과 미관측 | R04_이전, R04_재입력, R05_영상, R05_기술, R04_직접재판독 |

### PROMPIE-P20 · FAQ

[R03 PROMPIE-P20](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p20) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 문항별 답변 · FAQ | 문자열 반복 | 미확인 | 정해진 문항별 15~1,000자 | 미확인 | 미확인 | R04_재입력, R05_영상, R05_기술; R04 12/11 화면 및 저장 요청 보고; 원문 재판독 전 |

### PROMPIE-P21 · 포트폴리오

[R03 PROMPIE-P21](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p21) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 영상 링크 · 포트폴리오 | URL | 미확인 | 전체 입력 폼 미확인 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### PROMPIE-P22 · 링크 및 리뷰

[R03 PROMPIE-P22](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p22) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 외부 링크 · 링크 및 리뷰 | URL | 미확인 | 전체 입력 폼 미확인 | 미확인 | 미확인 | R04_재입력; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| PROMPIE-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01) |
| PROMPIE-P01.1 · 사이드 메뉴 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p01-1) |
| PROMPIE-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p02) |
| PROMPIE-P03 · 최초 전문가 준비 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p03) |
| PROMPIE-P04 · 전문가 프로필 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p04) |
| PROMPIE-P05 · 기본 정보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p05) |
| PROMPIE-P14 · 이력 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P14](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p14) |
| PROMPIE-P18 · 신규 커리큘럼 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P18](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p18) |
| PROMPIE-P19.2 · 저장 확인 안내 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P19.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-2) |
| PROMPIE-P19.3 · 커리큘럼 삭제 확인 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P19.3](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p19-3) |
| PROMPIE-P23 · 공개 프로필 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 PROMPIE-P23](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#prompie-p23) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/prompie.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_프람피_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/prompie-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L270-L292) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_프람피_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 전문가 계정(기존 등록), 로그인 상태","등록물 상태":"보컬 레슨·랩 레슨이 이미 제공 서비스에 있음","관측일":"영상 12/10, DOM 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-1_프람피_전문가_프로필_진입.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-2-1_프로필_기본_정보.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-2-2_전문가_소개_편집.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-2-3_학력과_이력_목록.mp4) / [6](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-2-4_경력과_레슨지도_이력_추가_양식.mp4) / [7](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/1-3_위치_및_이동_설정.mp4) / [8](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/프람피/2-1-1_제공_레슨_분야_진입과_현재_서비스.mp4) |
| R05_기술 | 12/11 로그인된 기존 전문가 계정의 소개, 위치 및 이동, 제공 레슨 분야에서 HTML 요소와 화면을 확인했다. 기본 정보와 이력은 12/10 사용자 촬영본으로 대조했다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_재입력 | R04 지정 전문가 계정(숨고와 같은 사람), 제목/FAQ 같은 값 재저장; R05 기존 분야 등록 계정; 요청 원문/행동 로그 임시 폴더; 영상·원문 직접 재판독 전 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/recordings/2026-12-11_R04_프람피_같은값_재저장_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-reentry-20261211) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_프람피_같은값_재저장_화면녹화_상세보고서_v0.1.md) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/prompie-mvp-20261210/03_price_typed.png) |

## 미확인 및 검증 범위

- 신규 분야/커리큘럼/가격 행 등록 및 삭제
- 레슨 상품/프로필·분야의 관계 범위 합의
- 커리큘럼 17칸 원본 대조 및 조건
- 실제 요청 본문과 서버 거부, 각 하위 URL·원본 접근
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
