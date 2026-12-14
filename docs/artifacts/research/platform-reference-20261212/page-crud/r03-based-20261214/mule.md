# 뮬 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](mule.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json).

기존 조사에서 식별한 등록물 및 상태 유지.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
MULE_P01["P01 대표 홈<br/>https://www.mule.co.kr/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 로그인(12/10 홈 캡처)"]
MULE_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
MULE_P03["P03 개인레슨 게시판<br/>https://www.mule.co.kr/bbs/info/lesson<br/>관측: 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
MULE_P04["P04 개인레슨 글 작성하기<br/>https://www.mule.co.kr/bbs/info/lesson?v=w<br/>관측: 로그인(로그아웃 표시) / 새 글(기존 글 없음 기록)"]
MULE_P04_1["P04.1 주소검색<br/>부모 P04<br/>관측: 로그인(보고) / 새 글 작성 세션; 시작시 본인 글 없음 보고"]
MULE_P05["P05 프리미엄 결제<br/>/premium/lesson/{글번호} (보고된 상대경로)<br/>관측: 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
MULE_P06["P06 게시글 상세<br/>https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} (R04 경로 패턴)<br/>관측: 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
MULE_P06_1["P06.1 삭제 확인<br/>부모 P06<br/>관측: 로그인(보고) / 신규 시연 글, 무료 게시 분기(보고)"]
MULE_P06_2["P06.2 삭제 결과 안내 후보<br/>부모 P06/목록<br/>관측: 로그인(보고) / 신규 시연 글 삭제 후 조회(보고)"]
MULE_P07["P07 수정 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
MULE_P03 -.->|"C · 신규 개인레슨 게시글<br/>로그인<br/>개인레슨 글 작성하기"| MULE_P04
MULE_P04 -.->|"C · 신규 게시글<br/>주소 입력 필요 시<br/>주소검색 열기"| MULE_P04_1
MULE_P04_1 -.->|"C · 신규 게시글<br/>주소검색 열림<br/>취소"| MULE_P04
MULE_P04 -.->|"C · 신규 게시글<br/>필드 입력·약관 동의<br/>저장"| MULE_P05
MULE_P05 -.->|"C · 신규 게시글<br/>무료 분기<br/>유료서비스 이용안함"| MULE_P06
MULE_P03 -.->|"R · 게시글<br/>목록의 대상<br/>글 보기"| MULE_P06
MULE_P06 -.->|"D · 본인 게시글<br/>본인 글<br/>삭제"| MULE_P06_1
MULE_P06_1 -.->|"D · 본인 게시글<br/>삭제 확인<br/>확인"| MULE_P06_2
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| MULE-P01 · 대표 홈 | 페이지 | https://www.mule.co.kr/ (R03 비고/관측 여부는 근거 참조) [X] | 로그인: 로그인(12/10 홈 캡처); 계정: 회원 계정; 신규 여부 미확인; 준비: 미확인; 등록물: 홈에서 미확인; 기타: 개인레슨 메뉴 표시 | X — 홈 출발→개인레슨 연속 전이 미확인 · [R03 MULE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01) |
| MULE-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 로그인 및 복귀 미확인 · [R03 MULE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02) |
| MULE-P03 · 개인레슨 게시판 | 페이지 | https://www.mule.co.kr/bbs/info/lesson [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 권한 관측; 인증·준비 항목 미확인; 등록물: 새 글 작성 세션; 시작시 본인 글 없음 보고; 기타: 개인레슨, 보컬레슨 | △ — M01 목록 게시 확인, 목록→글쓰기/상세 보고, D 동일 행 재확인 부족 · [R03 MULE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03) |
| MULE-P04 · 개인레슨 글 작성하기 | 페이지 | https://www.mule.co.kr/bbs/info/lesson?v=w [O] | 로그인: 로그인(로그아웃 표시); 계정: 기존 로그인 회원; 가입 시점 미확인; 준비: 글쓰기 접근; 준비 항목 미확인; 등록물: 새 글(기존 글 없음 기록); 기타: 구분 미선택·지역 무관; 직접 URL 이동, 쓰기 없음 | △ — STEP02 작성 폼, 저장→프리미엄 보고/M02 결과; 실제 요청 없음 · [R03 MULE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) |
| MULE-P04.1 · 주소검색 | 영역 / MULE-P04 | 부모 P04 [△] / 기존 보고: 상위 글쓰기 URL | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 권한 관측; 인증·준비 항목 미확인; 등록물: 새 글 작성 세션; 시작시 본인 글 없음 보고; 기타: 개인레슨, 보컬레슨 | △ — 주소검색 열기/취소 보고, 상위 P04 참조; 주소 적용 미확인 · [R03 MULE-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1) |
| MULE-P05 · 프리미엄 결제 | 페이지 | /premium/lesson/{글번호} (보고된 상대경로) [△] / 기존 보고: /premium/lesson/{글번호} (관측 경로) | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 게시/삭제 접근 기록; 인증·준비 미확인; 등록물: 신규 시연 글, 무료 게시 분기(보고); 기타: 프리미엄 안내; 유료 결제 없음; 차감 안내 | △ — 프리미엄 안내→무료 게시 보고, M01/M02 결과. 유료 미확인 · [R03 MULE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05) |
| MULE-P06 · 게시글 상세 | 페이지 | https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} (R04 경로 패턴) [△] / 기존 보고: https://www.mule.co.kr/bbs/info/lesson?v=v&idx={글번호} (R04 보고의 경로/쿼리 패턴; 실제 전체 URL 영상 재확인) | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 게시/삭제 접근 기록; 인증·준비 미확인; 등록물: 신규 시연 글, 무료 게시 분기(보고); 기타: 프리미엄 안내; 유료 결제 없음; 차감 안내 | △ — M02 상세 및 M03 수정/삭제 버튼, C/R 결과 화면 확인; U 진입/D 실행 미확인 · [R03 MULE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) |
| MULE-P06.1 · 삭제 확인 | 팝업 / MULE-P06 | 부모 P06 [△] / 기존 보고: 상위 상세 URL | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 게시/삭제 접근 기록; 인증·준비 미확인; 등록물: 신규 시연 글, 무료 게시 분기(보고); 기타: 프리미엄 안내; 유료 결제 없음; 차감 안내 | △ — 포인트 차감 안내 보고, 확인·실제 차감 미확인 · [R03 MULE-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1) |
| MULE-P06.2 · 삭제 결과 안내 후보 | 알림 후보 / MULE-P06 | 부모 P06/목록 [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 권한; 기타 준비 미확인; 등록물: 신규 시연 글 삭제 후 조회(보고); 기타: 포인트 안내; 정확 대상 확인 STEP03 | △ — M04 존재하지 않는 글 안내, 동일 ID 미확인; M05 스크롤 다름 · [R03 MULE-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2) |
| MULE-P07 · 수정 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — M03 수정 버튼 존재; 수정 화면/저장 미관측 · [R03 MULE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | MULE-P01 | 로그인 회원 | 사용자 · 개인레슨 메뉴 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 홈→게시판 연속 전이 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 계정 | MULE-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 신규 개인레슨 게시글 | MULE-P03 | 로그인 | 사용자 · 개인레슨 글 작성하기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P04 · 글쓰기 폼; 실제 URL DOM 추출 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 신규 게시글 | MULE-P04 | 주소 입력 필요 시 | 사용자 · 주소검색 열기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P04.1 · 검색 영역 보고; 적용 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 신규 게시글 | MULE-P04.1 | 주소검색 열림 | 사용자 · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P04 · 닫기 보고; 선택·반영 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 신규 게시글 | MULE-P04 | 필드 입력·약관 동의 | 사용자 · 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P05 · 프리미엄 안내 보고; 쓰기 원문 없음 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 신규 게시글 | MULE-P05 | 무료 분기 | 사용자 · 유료서비스 이용안함 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P06 · 게시글 상세 표시 보고; 동일 목록 원문 연속 확인 전 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 신규 게시글 | MULE-P05 | 유료 분기 | 사용자 · 결제하기 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 유료 결제 결과·비용 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 게시글 | MULE-P03 | 목록의 대상 | 사용자 · 글 보기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P06 · 글 상세·내용 표시; 대상 동일성 추가 확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 기존 게시글 | MULE-P06 | M03 수정 버튼 표시 | 사용자 · 수정 실행 미관측 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 수정 URL/폼/저장/재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 게시글 | MULE-P06 | 본인 글 | 사용자 · 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P06.1 · 포인트 차감 확인 안내 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 본인 게시글 | MULE-P06.1 | 삭제 확인 | 사용자 · 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | MULE-P06.2 · 존재하지 않는 글 안내/목록 보고; 동일 ID·포인트 차감 검증 전 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| 본인 게시글 | MULE-P06.1 | 삭제 확인 | 미확인(사용자 또는 플랫폼) · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 취소 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 개인레슨 게시글 1건 | R04: 글 보기 및 개인레슨 목록 노출 보고; R05: 무료 선택 후 게시글 상세 표시, 등록 후 동일 목록 확인은 보고 범위 구분. | 동일 글 주소와 목록에서 요청 내용 공개 확인 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"무료 공개 경로 보고, 유료 별도 결과·조건·서버 제약 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 무료 게시 사례 관측; 유료 결제는 별도 결과로 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| U · 기존 게시글 | 미관측 | 동일 글 변경값 재조회 일치 | {"경로":"미관측","입력":"미관측","근거":"미관측","남은공백":"게시 후 수정 미관측","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 수정 전체 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| D · 본인 글 | 글 없음 확인 보고; 포인트 잔액 미확인 | 동일 글 주소 및 목록에서 부재 | {"경로":"결과 기록","입력":"해당 없음 후보","근거":"부분","남은공백":"삭제 후 동일 주소 부재 보고; 비용 실제 잔액/취소 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 삭제 사례 관측; 포인트 증감 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| R · 개인레슨 목록·상세 | 동일 글 상세/목록 노출 보고 | 대상 글 번호와 내용 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"목록/상세 조회 보고, 필터·상태·오류 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 오류 및 목록 필터 분기 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### MULE-P04 · 개인레슨 글 작성하기

[R03 MULE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 구분 · 개인레슨 글 작성하기 | 선택 | 화면 별표; DOM required 속성 없음 | 기타레슨·베이스레슨·드럼레슨·이론/작편곡·보컬레슨·음향/믹싱/미디·건반/피아노·교환레슨·그외 / 허용값: 기타레슨; 베이스레슨; 드럼레슨; 이론/작편곡; 보컬레슨; 음향/믹싱/미디; 건반/피아노; 교환레슨; 그외 / 기본값: 빈 값(필수선택 표시) | DOM id=input-category | 실제 쓰기 요청 키 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 지역 · 개인레슨 글 작성하기 | 선택 | 선택 | DOM 선택지 17개(무관+16개 시·도, 세종 없음); 실제 서버 허용 미확인 / 허용값: 무관; 서울; 광주; 대구; 대전; 부산; 울산; 인천; 경기; 강원; 경남; 경북; 전남; 전북; 충남; 충북; 제주 / 기본값: 무관 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 주소 · 개인레슨 글 작성하기 | 주소 검색 | 선택 | 등록 시 지도 표시 안내 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 홈페이지 · 개인레슨 글 작성하기 | URL | 선택 | 프로토콜 포함 전체 경로 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 전화번호 · 개인레슨 글 작성하기 | 문자열 | 선택 | 9~11자리, 0504 안심번호 불가 JS 보고 | input type=tel id=input-sell-tel | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; DOM 추출 및 화면 직접 확인; JS 길이/안심번호 조건은 보고 |
| 팩스 · 개인레슨 글 작성하기 | 문자열 | 선택 | 전화/팩스 규칙 각각 적용 재확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 수강료 · 개인레슨 글 작성하기 | 숫자 | 미확인 | DOM type=number, min=0, step=1000, max 없음; 원 단위, 쉼표 없이 안내; 서버 집행 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 메인사진 · 개인레슨 글 작성하기 | 파일 | 선택 | 프리미엄/메인 노출, 1개; 없으면 본문 첫 이미지 안내 | DOM id=input-main-img | 실제 쓰기 요청 키 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 사운드클라우드 · 개인레슨 글 작성하기 | URL | 선택 | 전체 경로 안내 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 제목 · 개인레슨 글 작성하기 | 문자열 | 화면 별표; DOM required/maxlength 속성 없음 | 길이 및 서버 제약 미확인 | DOM id=input-title | 실제 쓰기 요청 키 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 본문 · 개인레슨 글 작성하기 | HTML | 미확인 | 외부 이미지 주소 금지 JS 보고 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 약관 동의 · 개인레슨 글 작성하기 | 체크 | 화면 필수 | 미동의 거부 실제 결과 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 구분/제목 화면 필수와 HTML required 미표시 구별 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독 |
| 구분 선택 후 같은 기본 입력 구성 사례 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독 |
| 상단 사이트 공용 검색은 업무 입력 폼에서 제외(DOM search); 약관 동의 UI는 DOM 추출 범위에 없고 보고로 확인 | R04_이전, R05_영상, R05_기술, R04_DOM, R04_직접재판독 |

### MULE-P04.1 · 주소검색

[R03 MULE-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p04-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 도로명주소·건물명 · 주소검색 | 문자열 | 미확인 | 검색 조건/결과 선택 후 반영 미확인 | DOM id=search-map-text | 미확인 | R04_이전, R05_영상, R05_기술; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| MULE-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p01) |
| MULE-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p02) |
| MULE-P03 · 개인레슨 게시판 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p03) |
| MULE-P05 · 프리미엄 결제 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p05) |
| MULE-P06 · 게시글 상세 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06) |
| MULE-P06.1 · 삭제 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-1) |
| MULE-P06.2 · 삭제 결과 안내 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P06.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p06-2) |
| MULE-P07 · 수정 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 MULE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#mule-p07) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/mule.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_뮬_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/mule-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L293-L316) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_뮬_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 계정, 로그인 상태","등록물 상태":"관측 시작 시 본인 게시글 없음(영상 기준)","관측일":"영상 12/10, DOM 12/11","네트워크":"약관(자동 수집 금지)으로 이번 조사 제외"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/뮬/1-1_뮬_개인레슨_게시판_진입.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/뮬/1-2_뮬_글쓰기_진입.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/뮬/2-1_뮬_보컬레슨_분류_선택.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/뮬/2-2_뮬_작성_저장_무료_게시와_삭제.mp4) |
| R05_기술 | 12/11 로그인된 개인레슨 글쓰기 화면에서 Elements와 접근성 트리를 확인했다. 보컬레슨 선택과 주소검색 열기·닫기는 현재 화면에서 관찰했고, 저장 이후 무료 게시와 삭제 안내는 12/10 촬영본에 근거한다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_DOM | 회원 로그인, 새 개인레슨 글, 읽기 전용; 추출 DOM만, 전체 DOM/HTML/네트워크 미보존 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/observation.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.dom-fields.json) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/observations/recheck-20261211/mule-lesson-write.png) |

## 미확인 및 검증 범위

- 게시 후 수정·정확한 목록/상세 URL 패턴 추가 확인
- 유료 분기 별도 결과/비용, 삭제 실제 포인트 잔액 증감
- 제목·본문 길이와 서버 제약
- 전체 서버 HTML/DOM/네트워크 원문 보존
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
