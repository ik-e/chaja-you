# 힙합플레이야 — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](hiphopplaya.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json).

기존 조사에서 식별한 등록물 및 상태 유지.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
HIPHOPPLAYA_P01["P01 대표 홈<br/>https://hiphopplaya.com/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 로그인(H10) / 신규 시연 글 작성"]
HIPHOPPLAYA_P01_1["P01.1 계정 메뉴<br/>부모 P01<br/>관측: 로그인(보고) / 신규 시연 글 작성"]
HIPHOPPLAYA_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
HIPHOPPLAYA_P03["P03 내가 쓴 글<br/>미확인<br/>관측: 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
HIPHOPPLAYA_P04["P04 홍보 게시판<br/>https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise<br/>관측: 로그인(보고) / 신규 작성 폼"]
HIPHOPPLAYA_P04_1["P04.1 로그인 안내<br/>미확인<br/>관측: 비로그인(보고)"]
HIPHOPPLAYA_P05["P05 글쓰기<br/>https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise<br/>관측: 로그인(보고) / 신규 작성 폼"]
HIPHOPPLAYA_P05_1["P05.1 글 옵션·임시저장/불러오기<br/>부모 P05<br/>관측: 로그인(보고) / 신규 작성 폼"]
HIPHOPPLAYA_P05_2["P05.2 실명 정보 안내<br/>부모 P05<br/>관측: 로그인(보고) / 신규 시연 글 작성"]
HIPHOPPLAYA_P06["P06 글 보기<br/>https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} (보고)<br/>관측: 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
HIPHOPPLAYA_P06_1["P06.1 삭제 확인<br/>부모 P06<br/>관측: 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
HIPHOPPLAYA_P07["P07 수정 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
HIPHOPPLAYA_P08["P08 글 없음 안내 화면 후보<br/>기존 글 주소(보고)<br/>관측: 로그인(보고) / 신규 시연 공개 글 및 삭제 대상(보고)"]
HIPHOPPLAYA_P01 -.->|"공통/R · 회원 계정<br/>로그인<br/>계정 메뉴 표시"| HIPHOPPLAYA_P01_1
HIPHOPPLAYA_P01_1 -.->|"R · 내가 쓴 글<br/>로그인<br/>내가 쓴 글 선택"| HIPHOPPLAYA_P03
HIPHOPPLAYA_P04 -.->|"C · 신규 홍보 글<br/>비로그인<br/>글쓰기 시도"| HIPHOPPLAYA_P04_1
HIPHOPPLAYA_P04 -.->|"C · 신규 홍보 글<br/>로그인<br/>글쓰기"| HIPHOPPLAYA_P05
HIPHOPPLAYA_P05 -.->|"C · 신규 홍보 글<br/>글쓰기<br/>글 옵션/임시저장·불러오기 컨트롤 접근"| HIPHOPPLAYA_P05_1
HIPHOPPLAYA_P05 -.->|"C · 신규 홍보 글<br/>R04 계정, 분류/제목/본문 입력<br/>글 등록"| HIPHOPPLAYA_P05_2
HIPHOPPLAYA_P05_2 -.->|"C · 신규 홍보 글<br/>실명 안내 표시<br/>확인"| HIPHOPPLAYA_P06
HIPHOPPLAYA_P04 -.->|"R · 홍보 글<br/>목록에서 대상 선택<br/>글 보기"| HIPHOPPLAYA_P06
HIPHOPPLAYA_P06 -.->|"D · 본인 글<br/>본인 작성 글<br/>삭제"| HIPHOPPLAYA_P06_1
HIPHOPPLAYA_P06_1 -.->|"D · 본인 글<br/>확인창<br/>확인"| HIPHOPPLAYA_P04
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| HIPHOPPLAYA-P01 · 대표 홈 | 페이지 | https://hiphopplaya.com/ (R03 비고/관측 여부는 근거 참조) [△] | 로그인: 로그인(H10); 계정: 기존 회원 계정(H10 보고); 준비: 실명 안내 표시; 실제 인증 상태·사전 준비 미확인; 등록물: 신규 시연 글 작성; 기타: 대표 홈 및 계정 메뉴 표시 | △ — 홈→계정 메뉴 보고, 홍보 게시판 전체 진입 미확인 · [R03 HIPHOPPLAYA-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01) |
| HIPHOPPLAYA-P01.1 · 계정 메뉴 | 메뉴 / HIPHOPPLAYA-P01 | 부모 P01 [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 표시; 실제 인증 상태·사전 준비 미확인; 등록물: 신규 시연 글 작성; 기타: 홍보 분류; 직접 로그인, 글 옵션 선택 기록 | △ — 계정 메뉴/내가 쓴 글 선택 경로 보고 · [R03 HIPHOPPLAYA-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01-1) |
| HIPHOPPLAYA-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 수동 로그인 보고, 실제 로그인 화면 및 복귀 미확인 · [R03 HIPHOPPLAYA-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p02) |
| HIPHOPPLAYA-P03 · 내가 쓴 글 | 페이지 후보 | 미확인 [X] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 확인 보고; 인증 완료 여부 미확인; 등록물: 신규 시연 공개 글 및 삭제 대상(보고); 기타: 홍보; 동일 글 결과 검증 STEP03 | △ — 내가 쓴 글 재조회 보고, 동일 글 목록 원본 미확인 · [R03 HIPHOPPLAYA-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p03) |
| HIPHOPPLAYA-P04 · 홍보 게시판 | 페이지 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 접근; 실명 인증/준비 상태 미확인; 등록물: 신규 작성 폼; 기타: 홍보 게시판; 등록 미실행 | △ — H02/H04 홍보 목록 전후, C/R 결과 표시, D 동일 ID/U 미확인 · [R03 HIPHOPPLAYA-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) |
| HIPHOPPLAYA-P04.1 · 로그인 안내 | 알림/이동 / HIPHOPPLAYA-P04 | 미확인 [X] / 기존 보고: 정확 URL 미확인 | 로그인: 비로그인(보고); 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 글쓰기 시 로그인 안내/이동 보고 | △ — 비로그인 글쓰기 로그인 안내 보고, 실제 복귀 미확인 · [R03 HIPHOPPLAYA-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04-1) |
| HIPHOPPLAYA-P05 · 글쓰기 | 페이지 | https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 접근; 실명 인증/준비 상태 미확인; 등록물: 신규 작성 폼; 기타: 홍보 게시판; 등록 미실행 | △ — 글쓰기/등록 보고, H01 결과; POST 원문 미확인 · [R03 HIPHOPPLAYA-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) |
| HIPHOPPLAYA-P05.1 · 글 옵션·임시저장/불러오기 | 영역 / HIPHOPPLAYA-P05 | 부모 P05 [△] / 기존 보고: https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 접근; 실명 인증/준비 상태 미확인; 등록물: 신규 작성 폼; 기타: 홍보 게시판; 등록 미실행 | △ — 글 옵션 기록, 상위 P05 참조; 임시저장/복원 결과 미확인 · [R03 HIPHOPPLAYA-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-1) |
| HIPHOPPLAYA-P05.2 · 실명 정보 안내 | 알림 / HIPHOPPLAYA-P05 | 부모 P05 [△] / 기존 보고: 상위 글쓰기 URL | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 표시; 실제 인증 상태·사전 준비 미확인; 등록물: 신규 시연 글 작성; 기타: 홍보 분류; 직접 로그인, 글 옵션 선택 기록 | △ — 실명 정보 안내 후 게시 보고; 조건/팝업 원본 미확인 · [R03 HIPHOPPLAYA-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-2) |
| HIPHOPPLAYA-P06 · 글 보기 | 페이지 | https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} (보고) [△] / 기존 보고: https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id} (관측 키 패턴) | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 확인 보고; 인증 완료 여부 미확인; 등록물: 신규 시연 공개 글 및 삭제 대상(보고); 기타: 홍보; 동일 글 결과 검증 STEP03 | △ — H01/H03 제목/본문 및 수정·삭제 버튼, C/R 화면 확인; U/D 결과 공백 · [R03 HIPHOPPLAYA-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) |
| HIPHOPPLAYA-P06.1 · 삭제 확인 | 팝업 / HIPHOPPLAYA-P06 | 부모 P06 [△] / 기존 보고: 상위 글 보기 URL | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 확인 보고; 인증 완료 여부 미확인; 등록물: 신규 시연 공개 글 및 삭제 대상(보고); 기타: 홍보; 동일 글 결과 검증 STEP03 | △ — 삭제 확인창/실행 보고, H03 버튼만 · [R03 HIPHOPPLAYA-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06-1) |
| HIPHOPPLAYA-P07 · 수정 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 수정 버튼 존재(H01/H03); 수정 화면·저장 미관측 · [R03 HIPHOPPLAYA-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p07) |
| HIPHOPPLAYA-P08 · 글 없음 안내 화면 후보 | 화면 후보 | 기존 글 주소(보고) [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 실명 안내 확인 보고; 인증 완료 여부 미확인; 등록물: 신규 시연 공개 글 및 삭제 대상(보고); 기타: 홍보; 동일 글 결과 검증 STEP03 | △ — H04 홍보 목록 복귀·행 일부 부재, 오류 안내/동일 주소 미확인 · [R03 HIPHOPPLAYA-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p08) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 회원 계정 | HIPHOPPLAYA-P01 | 로그인 | 사용자 · 계정 메뉴 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P01.1 · 내가 쓴 글 등 메뉴 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 계정 | HIPHOPPLAYA-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 경로 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 신규 홍보 글 | HIPHOPPLAYA-P04 | 비로그인 | 사용자 · 글쓰기 시도 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P04.1 · 로그인 안내 보고; 실제 복귀 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 신규 홍보 글 | HIPHOPPLAYA-P04 | 로그인 | 사용자 · 글쓰기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P05 · 작성 폼 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 신규 홍보 글 | HIPHOPPLAYA-P05 | 글쓰기 | 사용자 · 글 옵션/임시저장·불러오기 컨트롤 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P05.1 · 선택 옵션 기록; 복구 결과 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 신규 홍보 글 | HIPHOPPLAYA-P05 | R04 계정, 분류/제목/본문 입력 | 사용자 · 글 등록 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P05.2 · 실명 정보 안내 보고; 정확 조건/원본 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 신규 홍보 글 | HIPHOPPLAYA-P05.2 | 실명 안내 표시 | 사용자 · 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P06 · 글 상세 및 목록 게시 보고; 쓰기 원문 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-2) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 신규 홍보 글 | HIPHOPPLAYA-P05 | 카테고리 미선택/본문 공란 | 플랫폼 · 등록 검사 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · JS 차단 규칙 기록; 실제 실행 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 회원 계정 | HIPHOPPLAYA-P01 | 로그인 | 사용자 · 계정 메뉴 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P01.1 · 내가 쓴 글 등 메뉴 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 내가 쓴 글 | HIPHOPPLAYA-P01.1 | 로그인 | 사용자 · 내가 쓴 글 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P03 · 목록 재조회 보고; 정확 URL 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p03) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 홍보 글 | HIPHOPPLAYA-P04 | 목록에서 대상 선택 | 사용자 · 글 보기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P06 · 제목/본문 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 기존 글 | HIPHOPPLAYA-P06 | H01/H03 수정 버튼 | 사용자 · 수정 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 수정 화면·저장·재조회 미관측 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 글 | HIPHOPPLAYA-P06 | 본인 작성 글 | 사용자 · 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P06.1 · 확인창 보고 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 본인 글 | HIPHOPPLAYA-P06.1 | 확인창 | 사용자 · 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPPLAYA-P04 · 홍보 목록 복귀·부재 보고; 동일 ID 직접 확인 전 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06-1) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| 본인 글 | HIPHOPPLAYA-P06.1 | 확인창 | 미확인(사용자 또는 플랫폼) · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 취소 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 홍보 게시판 글 1건 | R04 글 주소 및 홍보 목록 노출 보고 | 같은 글 주소·목록에서 요청 내용 확인 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"홍보 게시 관측, 실명·첨부·옵션·임시저장 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; R05는 작성 화면/JS까지만; 게시 조건 일반화 금지 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| U · 기존 글 | 미관측 | 동일 글 변경값 저장 후 재조회 일치 | {"경로":"미관측","입력":"미관측","근거":"미관측","남은공백":"게시 후 수정 미관측","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 수정 전체 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| D · 본인 글 | 글 없음/목록 부재 보고 | 같은 글 주소 접근 불가 및 목록 부재 | {"경로":"결과 기록","입력":"해당 없음 후보","근거":"부분","남은공백":"삭제 부재 보고; 확인 취소/상태 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 실제 삭제 사례; HTTP 결과 및 다른 계정 조건 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| R · 홍보 목록·글 보기 | 목록과 상세에 글 표시 | 대상 식별자 및 내용 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"목록/상세 관측, 필터와 조회 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 조회 오류 분기 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### HIPHOPPLAYA-P05 · 글쓰기

[R03 HIPHOPPLAYA-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 카테고리 · 글쓰기 | 단일 선택 | HTML required/JS 검사 | 음악홍보·구인·홍보; 초기 미선택 | HTML/JS form name 또는 키 관찰 보고: ca_name | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 제목 · 글쓰기 | 문자열 | HTML required | maxlength 미표시; 서버 길이 미확인 | HTML/JS form name 또는 키 관찰 보고: wr_subject | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 본문 · 글쓰기 | HTML | JS 공란 검사 | TinyMCE; 길이 미확인 | HTML/JS form name 또는 키 관찰 보고: wr_content | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 첨부 · 글쓰기 | 파일 | 미확인 | HTML 설정값 200개/300MB; 실제 수락 미확인 | 미확인 | 미확인 | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 카테고리 미선택/본문 공란 JS 차단, 실제 실패 미실험 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 설문/경고/시리즈 하위 입력; 표시·필수 조합 재확인 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 구독자 알림방지/검색엔진 노출방지는 R04 시연 선택 사례, 효과는 안내/보고와 별도 검증 필요 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |

### HIPHOPPLAYA-P05.1 · 글 옵션·임시저장/불러오기

[R03 HIPHOPPLAYA-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-1) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 설문조사 · 글쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: do_poll | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 경고문구 · 글쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: warning_checkbox | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 시리즈 · 글쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: series_open | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 구독자 알림방지 · 글쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: no_push | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 검색엔진 노출방지 · 글쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: member_only | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 경고문구 종류 · 글쓰기 | 단일 선택 | 조건부 미확인 | 스포일러·혐오자료·후방 주의 | HTML/JS form name 또는 키 관찰 보고: wr_8 | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 설문 질문 · 글쓰기 | 문자열 | 조건부 미확인 | 설문 활성 시 | HTML/JS form name 또는 키 관찰 보고: wr_9 | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 설문 기간 · 글쓰기 | 숫자 | 조건부 미확인 | 기본 15, maxlength 2, 최대 30일 안내 | HTML/JS form name 또는 키 관찰 보고: PollTime | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 재투표 허용 · 글쓰기 | 체크 | 조건부 미확인 | 설문 활성 시 | HTML/JS form name 또는 키 관찰 보고: allowRePoll | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 복수 투표 · 글쓰기 | 체크 | 조건부 미확인 | 설문 활성 시 | HTML/JS form name 또는 키 관찰 보고: multiPoll | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 시리즈 제목 · 글쓰기 | 문자열 | 조건부 미확인 | 시리즈 활성 시 | HTML/JS form name 또는 키 관찰 보고: wr_trackback | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 카테고리 미선택/본문 공란 JS 차단, 실제 실패 미실험 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 설문/경고/시리즈 하위 입력; 표시·필수 조합 재확인 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 구독자 알림방지/검색엔진 노출방지는 R04 시연 선택 사례, 효과는 안내/보고와 별도 검증 필요 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| HIPHOPPLAYA-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01) |
| HIPHOPPLAYA-P01.1 · 계정 메뉴 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P01.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p01-1) |
| HIPHOPPLAYA-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p02) |
| HIPHOPPLAYA-P03 · 내가 쓴 글 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p03) |
| HIPHOPPLAYA-P04 · 홍보 게시판 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04) |
| HIPHOPPLAYA-P04.1 · 로그인 안내 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P04.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p04-1) |
| HIPHOPPLAYA-P05.2 · 실명 정보 안내 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p05-2) |
| HIPHOPPLAYA-P06 · 글 보기 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06) |
| HIPHOPPLAYA-P06.1 · 삭제 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P06.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p06-1) |
| HIPHOPPLAYA-P07 · 수정 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p07) |
| HIPHOPPLAYA-P08 · 글 없음 안내 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPPLAYA-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphopplaya-p08) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_힙합플레이야_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L317-L334) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_힙합플레이야_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 계정, 로그인 상태(12/11 11:13 재로그인)","관측일":"영상 12/11 00:39, HTML 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합플레이야/1-1_힙합플레이야_홍보_게시판.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합플레이야/1-2_힙합플레이야_글쓰기_진입.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합플레이야/2-1_힙합플레이야_카테고리_선택지.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합플레이야/2-2_힙합플레이야_제목_본문_글_옵션.mp4) |
| R05_기술 | 12/11 로그인된 계정으로 홍보 게시판 글쓰기 링크가 가리키는 작성 페이지 HTML을 받아 확인했다. 페이지 스크립트를 실행하지 않고 받은 HTML과 등록 전 검사 함수(fwrite_submit)만 읽었다. 입력·임시저장·글 등록은 하지 않았다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphopplaya-mvp-20261210/05_review_before_submit.png) |

## 미확인 및 검증 범위

- 기존 글 수정 및 재조회
- 실명 알림 계정별 조건 및 옵션별 실제 효과
- 첨부 한도·서버 제약·쓰기 원문
- 자동/수동 임시저장 결과 및 HTML/JS 원본
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
