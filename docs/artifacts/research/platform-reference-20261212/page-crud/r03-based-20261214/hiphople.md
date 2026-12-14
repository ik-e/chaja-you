# 힙합LE — R03 산출물 기반 플랫폼 레퍼런스

**R01 검토 작업본. 독립 검증 및 팀 합의 전.** [JSON 원본](hiphople.json) · [작성 기준](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) · [R03 체크리스트](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) · [R03 근거 색인](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) · [기존 통합 JSON](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json).

기존 조사에서 식별한 등록물 및 상태 유지.

R03의 화면 ID·관측 조건·전이 판정 유지. 기존 R01 통합 자료와 팀원 보고로 필드 및 동작을 보완한다. 보고를 직접 관측 또는 전체 CRUD 성공으로 승격하지 않는다. 관측 당시 조건과 실제 필수 접근 조건은 다르다.

## 1. 페이지 전이도

실선: 해당 한정 관측 분기. 점선: 기존 보고/부분 전이(보고에 등장하는 후보 화면 포함). 실제 도착이 미확인인 동작은 연결하지 않고 전이표에 표시한다. 동일 화면 내 값 변화 역시 전이표 참조. 노드의 상태는 관측 당시 조건이며 필수 접근 조건이 아니다. 연결선은 목적·대상·조건·동작. JSON 규칙에서 파생.

```mermaid
flowchart TD
HIPHOPLE_P01["P01 대표 홈<br/>https://hiphople.com/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 관측 상태 미확인"]
HIPHOPLE_P02["P02 로그인 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
HIPHOPLE_P03["P03 거래·장터<br/>https://hiphople.com/market (대표 경로 보고)<br/>관측: 로그인(보고) / 신규 폼; 이전 자동저장 상태는 별도 기술 사례"]
HIPHOPLE_P04["P04 레슨 목록<br/>https://hiphople.com/market/category/27718911<br/>관측: 로그인(보고) / 신규 폼; 이전 자동저장 상태는 별도 기술 사례"]
HIPHOPLE_P05["P05 쓰기<br/>https://hiphople.com/ (R03 비고/관측 여부는 근거 참조)<br/>관측: 로그인(보고) / 신규 시연 글 작성"]
HIPHOPLE_P05_1["P05.1 자동 저장 복구 확인<br/>부모 P05<br/>관측: 로그인(보고) / 이전 자동 저장본 있음(보고)"]
HIPHOPLE_P05_2["P05.2 분류·가격 표시<br/>부모 P05<br/>관측: 로그인(보고) / 신규 시연 글 작성"]
HIPHOPLE_P06["P06 게시글 상세<br/>https://hiphople.com/market/{글번호}<br/>관측: 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
HIPHOPLE_P07["P07 수정 화면 후보<br/>미확인<br/>관측: 관측 상태 미확인"]
HIPHOPLE_P08["P08 삭제 확인<br/>미확인<br/>관측: 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
HIPHOPLE_P09["P09 회원 정보<br/>미확인<br/>관측: 로그인(L10) / 이전 작성 글 표시; 시연 글은 별도 관측"]
HIPHOPLE_P10["P10 작성 글<br/>미확인<br/>관측: 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
HIPHOPLE_P11["P11 글 부재 안내 화면 후보<br/>기존 상세 URL(보고)<br/>관측: 로그인(보고) / 신규 시연 공개 글/삭제 대상(보고)"]
HIPHOPLE_P03 -.->|"R/C · 장터 레슨 목록<br/>기존 회원<br/>레슨 탭 선택"| HIPHOPLE_P04
HIPHOPLE_P04 -.->|"C · 신규 레슨 글<br/>로그인, 레슨 탭<br/>쓰기"| HIPHOPLE_P05
HIPHOPLE_P05 -.->|"C · 신규 레슨 글<br/>직접 진입은 분류 없음<br/>분류 레슨 선택·가격 입력"| HIPHOPLE_P05_2
HIPHOPLE_P05 -.->|"C · 새 작성/복구 후보<br/>이전 자동 저장본 존재 시<br/>쓰기 접근"| HIPHOPLE_P05_1
HIPHOPLE_P05 -.->|"C · 신규 레슨 글<br/>R04 직접 진입 후 레슨 선택, 입력<br/>등록"| HIPHOPLE_P06
HIPHOPLE_P04 -.->|"R · 기존 레슨 글<br/>목록에서 대상 선택<br/>글 보기"| HIPHOPLE_P06
HIPHOPLE_P06 -.->|"D · 본인 글<br/>기존 글<br/>삭제"| HIPHOPLE_P08
HIPHOPLE_P08 -.->|"D · 본인 글<br/>삭제 확인 화면<br/>삭제"| HIPHOPLE_P03
HIPHOPLE_P09 -.->|"R · 본인 작성 글<br/>회원 정보<br/>작성 글 확인"| HIPHOPLE_P10
```

## 2. 페이지 및 전이 정의표

### 2-1. 화면·관측 조건

| ID · 화면 | 유형/상위 | URL (R03 판정) / 보완 | 관측 조건 | R03 전이 판정 / 근거 |
| --- | --- | --- | --- | --- |
| HIPHOPLE-P01 · 대표 홈 | 페이지 | https://hiphople.com/ (R03 비고/관측 여부는 근거 참조) [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 홈→거래장터 전체 이동 미확인 · [R03 HIPHOPLE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p01) |
| HIPHOPLE-P02 · 로그인 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — 로그인 및 원래 경로 복귀 미확인 · [R03 HIPHOPLE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p02) |
| HIPHOPLE-P03 · 거래·장터 | 페이지 | https://hiphople.com/market (대표 경로 보고) [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 권한 접근; 준비 항목 미확인; 등록물: 신규 폼; 이전 자동저장 상태는 별도 기술 사례; 기타: 레슨 목록에서 진입; 초기 레슨 분류 | △ — 레슨 탭 선택 보고·L02 레슨 목록 · [R03 HIPHOPLE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p03) |
| HIPHOPLE-P04 · 레슨 목록 | 페이지 | https://hiphople.com/market/category/27718911 [△] | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 글쓰기 권한 접근; 준비 항목 미확인; 등록물: 신규 폼; 이전 자동저장 상태는 별도 기술 사례; 기타: 레슨 목록에서 진입; 초기 레슨 분류 | △ — L02 목록 결과, 쓰기/상세 진입 보고; D 동일 레슨 탭 재조회 미확인 · [R03 HIPHOPLE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) |
| HIPHOPLE-P05 · 쓰기 | 페이지 | https://hiphople.com/ (R03 비고/관측 여부는 근거 참조) [△] / 기존 보고: https://hiphople.com/ (act=dispBoardWrite, mid=market; 전체 URL 재확인) | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기 권한; 기타 준비 미확인; 등록물: 신규 시연 글 작성; 기타: 직접 진입 초기 분류 없음·가격 칸 표시 | △ — STEP02 작성 초기 상태 및 L01/L02 결과; 등록 요청/자동저장 원문 미확인 · [R03 HIPHOPLE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) |
| HIPHOPLE-P05.1 · 자동 저장 복구 확인 | 브라우저 확인창 / HIPHOPLE-P05 | 부모 P05 [△] / 기존 보고: 상위 쓰기 URL | 로그인: 로그인(보고); 계정: 회원 계정; 신규 여부 미확인; 준비: 인증·준비 미확인; 등록물: 이전 자동 저장본 있음(보고); 기타: 복구 확인창; 실제 복원 미확인 | △ — 자동저장 복구 확인창 보고; 복원/취소 이후 결과 미확인 · [R03 HIPHOPLE-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-1) |
| HIPHOPLE-P05.2 · 분류·가격 표시 | 영역 / HIPHOPLE-P05 | 부모 P05 [△] / 기존 보고: https://hiphople.com/ (act=dispBoardWrite, mid=market; 전체 URL 재확인) | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기 권한; 기타 준비 미확인; 등록물: 신규 시연 글 작성; 기타: 직접 진입 초기 분류 없음·가격 칸 표시 | △ — 진입 조건별 분류 차이/가격 표시; 상위 P05 저장 참조 · [R03 HIPHOPLE-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-2) |
| HIPHOPLE-P06 · 게시글 상세 | 페이지 | https://hiphople.com/market/{글번호} [△] | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기/삭제 접근 기록; 준비 미확인; 등록물: 신규 시연 공개 글/삭제 대상(보고); 기타: 레슨 분류; 별도 삭제 확인 | △ — L01 상세·수정/삭제 버튼, C/R 결과 표시; U/D 결과 미확인 · [R03 HIPHOPLE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) |
| HIPHOPLE-P07 · 수정 화면 후보 | 페이지 후보 | 미확인 [X] | 로그인: 미확인; 계정: 미확인; 준비: 미확인; 등록물: 미확인; 기타: 미확인 | X — L01 수정 버튼 표시, 수정 화면·저장 미관측 · [R03 HIPHOPLE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p07) |
| HIPHOPLE-P08 · 삭제 확인 | 별도 확인 화면 | 미확인 [X] / 기존 보고: 정확 URL 미확인 | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기/삭제 접근 기록; 준비 미확인; 등록물: 신규 시연 공개 글/삭제 대상(보고); 기타: 레슨 분류; 별도 삭제 확인 | △ — L03 별도 삭제 확인 직접 확인, 실행 및 동일 ID 부재 미확인 · [R03 HIPHOPLE-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p08) |
| HIPHOPLE-P09 · 회원 정보 | 페이지 | 미확인 [X] | 로그인: 로그인(L10); 계정: 기존 일반 회원 Lv.1(L10); 준비: 글쓰기 권한; 기타 준비 미확인; 등록물: 이전 작성 글 표시; 시연 글은 별도 관측; 기타: 직접 진입 초기 분류 없음·가격 칸 표시 | △ — 회원 정보→작성 글 보고, 연속 전이 미확인 · [R03 HIPHOPLE-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p09) |
| HIPHOPLE-P10 · 작성 글 | 페이지 | 미확인 [X] | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기/삭제 접근 기록; 준비 미확인; 등록물: 신규 시연 공개 글/삭제 대상(보고); 기타: 레슨 분류; 별도 삭제 확인 | △ — L05 작성 글 첫 페이지에 시연 글 없음, 전체 페이지/동일 ID 미확인 · [R03 HIPHOPLE-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p10) |
| HIPHOPLE-P11 · 글 부재 안내 화면 후보 | 화면 후보 | 기존 상세 URL(보고) [△] | 로그인: 로그인(보고); 계정: 일반 회원 Lv.1(보고); 신규 여부 미확인; 준비: 글쓰기/삭제 접근 기록; 준비 미확인; 등록물: 신규 시연 공개 글/삭제 대상(보고); 기타: 레슨 분류; 별도 삭제 확인 | △ — L04 전체 장터 복귀; 실제 대상 없음 알림·동일 주소 미확인 · [R03 HIPHOPLE-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p11) |


### 2-2. 목적별 동작 및 전이

관측=한정된 직접 분기/보존 행동 기록, 보고=팀원 보고, 부분=일부 화면·조건·행동만, 미확인=실제 전이/결과 미확인. 고정 수행 순서가 아니라 개별 규칙. 동작 문구는 관측상 대상 식별을 돕되 실제 DOM/요소 식별자가 없으면 미확인으로 유지한다.

#### 공통 — 인증·준비

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 계정 | HIPHOPLE-P01 | 로그인 | 미확인(사용자 또는 플랫폼) · 거래장터 진입 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 홈부터 전이 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p01) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 계정 | HIPHOPLE-P02 | 비로그인/만료 | 미확인(사용자 또는 플랫폼) · 로그인·복귀 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 실제 경로 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p02) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |

#### C — 등록

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 장터 레슨 목록 | HIPHOPLE-P03 | 기존 회원 | 사용자 · 레슨 탭 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P04 · 레슨 목록 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 신규 레슨 글 | HIPHOPLE-P04 | 로그인, 레슨 탭 | 사용자 · 쓰기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P05 · 작성 폼 초기 분류 레슨 기록 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 신규 레슨 글 | HIPHOPLE-P05 | 직접 진입은 분류 없음 | 사용자 · 분류 레슨 선택·가격 입력 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P05.2 · 가격 표시; 두 진입 조건 다름 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-2) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 새 작성/복구 후보 | HIPHOPLE-P05 | 이전 자동 저장본 존재 시 | 사용자 · 쓰기 접근 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P05.1 · 복구 확인창 보고; 실제 복원 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 복구 후보 | HIPHOPLE-P05.1 | 확인창 | 미확인(사용자 또는 플랫폼) · 확인 또는 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 복원/취소 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-1) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 신규 레슨 글 | HIPHOPLE-P05 | 작성 중 | 사용자 · 임시 저장 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 자동저장 표시/HTTP·재조회 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 신규 레슨 글 | HIPHOPLE-P05 | R04 직접 진입 후 레슨 선택, 입력 | 사용자 · 등록 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P06 · 글 상세/목록 노출 보고; 등록 요청 원문 미확인 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |

#### R — 조회

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 장터 레슨 목록 | HIPHOPLE-P03 | 기존 회원 | 사용자 · 레슨 탭 선택 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P04 · 레슨 목록 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p03) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 기존 레슨 글 | HIPHOPLE-P04 | 목록에서 대상 선택 | 사용자 · 글 보기 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P06 · 글과 가격 문자열 표시 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 본인 작성 글 | HIPHOPLE-P09 | 회원 정보 | 사용자 · 작성 글 확인 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P10 · 첫 페이지 시연 글 없음; 전체 페이지 및 동일 ID 미확인 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p09) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p10) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |

#### U — 수정

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 기존 글 | HIPHOPLE-P06 | L01 수정 버튼 | 사용자 · 수정 버튼 표시 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 수정 화면·저장·재조회 미관측 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |

#### D — 삭제

| 대상 | 현재 화면 | 조건 | 주체 · 동작 | 요소 식별 정보 | 도착 및 결과 | 판정 · 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| 본인 글 | HIPHOPLE-P06 | 기존 글 | 사용자 · 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P08 · 별도 삭제 확인 화면 직접 확인 기록 | 부분 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 본인 글 | HIPHOPLE-P08 | 삭제 확인 화면 | 사용자 · 삭제 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | HIPHOPLE-P03 · 장터 복귀 및 부재 보고; 동일 글 접근/동일 레슨 탭 검증 전 | 보고 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p08) / [R03 도착](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p03) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| 본인 글 | HIPHOPLE-P08 | 삭제 확인 화면 | 미확인(사용자 또는 플랫폼) · 취소 | 동작 문구/화면상의 대상 기준; 실제 요소 식별 정보 미확인 | 도착 미확인 · 취소 결과 미확인 | 미확인 · [R03 출발](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p08) / [통합 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |


### 2-3. 결과 판정

| 목적·대상 | 실제 관측/보고 결과 | 요청 완료 조건 | 기존 상위 판정/공백 |
| --- | --- | --- | --- |
| C · 장터 레슨 글 1건 | 동일 글 번호·목록 및 가격 문자열 표시 보고 | 동일 글 주소와 목록에서 요청 내용 공개 확인 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"장터 레슨 게시 관측, 저장 복구 및 첨부·분류 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; R04 게시 사례, R05 작성 구조; 진입별 비교 미완 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| U · 기존 글 | 미관측; 자동 저장 표시만으로 완료 아님 | 동일 글 변경값 저장 후 재조회 일치 | {"경로":"미관측","입력":"미관측","근거":"미관측","남은공백":"게시 후 수정 미관측","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 수정 전체 미관측 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| D · 본인 글 | 대상을 찾을 수 없다는 안내, 목록 부재 보고 | 동일 글 접근 불가 및 목록 부재 | {"경로":"결과 기록","입력":"해당 없음 후보","근거":"부분","남은공백":"삭제 부재 보고, 별도 확인 URL/취소 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 삭제 사례, HTTP 및 확인 페이지 URL 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| R · 레슨 목록·글 상세 | 글과 가격 표시 | 요청 글 및 내용/가격 식별 | {"경로":"결과 기록","입력":"부분","근거":"부분","남은공백":"목록/상세 관측, 필터/상태 조건 미확인","비고":"결과 기록은 한정된 대상의 결과 관찰 보고이지 Golden Case와 대표 분기 전수 충족 아님. 근거 부분은 이 세션에서 전체 영상·원시 기록 검증 미완."}; 목록·상세 오류 분기 미확인 · [기존 조사](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |

## 3. 입력 폼 및 제약 정의표

실제 화면 식별과 전송 키는 별개. 반복 구조는 물리 입력칸 수와 다르며 모든 필드·서버 제약이 확보되었다는 뜻이 아니다. 공통 근거는 화면 그룹과 아래 출처 표에서 참조한다.

### HIPHOPLE-P05 · 쓰기

[R03 HIPHOPLE-P05](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 제목 · 쓰기 | 문자열 | JS required | 1~250자 JS; DOM maxlength 없음 | HTML/JS form name 또는 키 관찰 보고: title | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 본문 · 쓰기 | HTML | JS required | CKEditor; 길이 미확인 | HTML/JS form name 또는 키 관찰 보고: content | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 사진 및 파일 첨부 · 쓰기 | 파일 배열 | 미확인 | 선택 즉시 업로드 설정; 장터 10MB/파일·20MB 합계 R04 응답 보고, 실제 거부 미확인 | HTML/JS form name 또는 키 관찰 보고: Filedata | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 태그 · 쓰기 | 문자열 | 선택 | 쉼표 구분, 길이/개수 미확인 | HTML/JS form name 또는 키 관찰 보고: tags | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 엮인글 허용 · 쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: allow_trackback | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 알림 · 쓰기 | 체크 | 선택 | 기본 미선택 | HTML/JS form name 또는 키 관찰 보고: notify_message | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 공개 범위 · 쓰기 | 단일 선택 | 미확인 | PUBLIC 하나, 기본 선택 | HTML/JS form name 또는 키 관찰 보고: status | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 레슨 탭 초기 레슨 / 직접 글쓰기 초기 분류 없음 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 두 경우 가격 칸 표시 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 이전 자동 저장본 존재 시 복구 확인 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |

### HIPHOPLE-P05.2 · 분류·가격 표시

[R03 HIPHOPLE-P05.2](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-2) · [기존 폼 정의](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json)

| 필드(구역/의미) | 입력 방식·타입 | 필수 | 개별 제약/허용값 | 화면 식별 | 데이터 키/전송 | 자료 참조·범위 |
| --- | --- | --- | --- | --- | --- | --- |
| 분류 · 쓰기 | 선택 | JS required | 분류 없음·판매·구매·레슨·믹스마스터·영상·아트워크·디자인·장소·구인구직·기타 | HTML/JS form name 또는 키 관찰 보고: category_srl | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |
| 가격 · 쓰기 | 문자열 | 필수 검사 대상 아님 | 숫자·문자·쉼표 혼합 입력, 공란/서버 검사 미확인 | HTML/JS form name 또는 키 관찰 보고: extra_vars1 | 실제 POST 요청에서의 키·전송값 미확인(폼 정의 관찰) | R04_이전, R05_영상, R05_기술, R04_직접재판독; 화면/DOM/JS 관찰 기록; 실제 서버 거부 미확인 |

**복합 조건/적용 규칙**

| 조건 및 적용 결과 | 자료 참조 |
| --- | --- |
| 레슨 탭 초기 레슨 / 직접 글쓰기 초기 분류 없음 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 두 경우 가격 칸 표시 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |
| 이전 자동 저장본 존재 시 복구 확인 | R04_이전, R05_영상, R05_기술, R04_직접재판독 |

### 입력 미정의 화면

| 페이지 | 현재 판정 |
| --- | --- |
| HIPHOPLE-P01 · 대표 홈 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P01](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p01) |
| HIPHOPLE-P02 · 로그인 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P02](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p02) |
| HIPHOPLE-P03 · 거래·장터 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P03](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p03) |
| HIPHOPLE-P04 · 레슨 목록 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P04](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p04) |
| HIPHOPLE-P05.1 · 자동 저장 복구 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P05.1](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p05-1) |
| HIPHOPLE-P06 · 게시글 상세 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P06](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p06) |
| HIPHOPLE-P07 · 수정 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P07](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p07) |
| HIPHOPLE-P08 · 삭제 확인 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P08](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p08) |
| HIPHOPLE-P09 · 회원 정보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P09](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p09) |
| HIPHOPLE-P10 · 작성 글 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P10](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p10) |
| HIPHOPLE-P11 · 글 부재 안내 화면 후보 | 입력 정의 없음 — 해당 없음과 미확인 구분 필요 · [R03 HIPHOPLE-P11](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md#hiphople-p11) |

### 관측 근거(공통 참조)

| ID | 조건/범위 | 원본 및 기존 보고 위치 |
| --- | --- | --- |
| R03_CHECK | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_PAGE-OBSERVATION-CHECKLIST.md) |
| R03_INDEX | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a4cc4869cf2394118793d6cacd88a0bc50b38e61/docs/members/R03/workspace/platform-observation/2026-12-14_R03_EVIDENCE-INDEX.md) |
| R01_BASE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/4c7dea26da7280c7710e7b506f81c4551cb43fb5/docs/artifacts/research/platform-reference-20261212/hiphople.json) |
| R03_PRIOR | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) |
| R01_RULE | 공통 | [자료](https://github.com/ik-e/chaja-you/blob/a0e18bba279f08050d2eb33b50eac08ff246bb4c/docs/human/responses/HRESP-20261214-01_platform-reference-completion.md) |
| R04_이전 | 12/10 시연 및 12/09 일부 기술 관측(조건·시점 분리); 12/09 및 일부 행동/통신 원문 로컬 임시 보관; 보고는 원본과 구분 | [1](https://github.com/ik-e/chaja-you/blob/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/recordings/2026-12-10_R04_힙합LE_MVP5단계_실제진행_녹화_v0.1.mp4) / [2](https://github.com/ik-e/chaja-you/tree/260272278f1e3d5f4c328527b693bb3c35fc2166/docs/members/R04/workspace/screenshots/hiphople-mvp-20261210) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L335-L355) / [4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_입력절차_재점검_종합보고서_v0.2.md) / [5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_힙합LE_MVP5단계_실제진행_화면녹화_상세보고서.md) |
| R05_영상 | {"계정":"사용자 본인 계정, 로그인 상태","등록물 상태":"이전 자동 저장본 있음(12/11)","관측일":"영상 12/11 00:47, HTML 12/11, 네트워크 12/11"}; 가림 사본 파일 경로 Git tree 대조 완료; 이번 검토에서 영상 재생·내용 전수 재판독 미수행 | [1](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/README.md) / [2](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합LE/1-1_힙합LE_거래장터_레슨_목록.mp4) / [3](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합LE/1-2_힙합LE_쓰기_진입.mp4) / [4](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합LE/2-1_힙합LE_레슨_카테고리.mp4) / [5](https://github.com/ik-e/chaja-you/blob/89035d44e2f24c68a7ae2628d58522507c89851d/docs/members/R05/workspace/recordings/힙합LE/2-2_힙합LE_가격_본문_설정과_등록_직전.mp4) |
| R05_기술 | 12/11 로그인된 계정으로 거래·장터 레슨 탭의 쓰기 링크가 가리키는 작성 페이지 HTML을 받아 확인했다. 쓰기 화면을 직접 열면 자동 저장본 복구 확인창이 뜨므로 스크립트를 실행하지 않고 받은 HTML과 입력 검사 스크립트만 읽었다. 입력·임시 저장·불러오기·등록은 하지 않았다.; HTML/DOM/HAR 원문 미보존; 요청 기록은 관찰 내용, 실제 쓰기 결과와 구분 | [1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| R03_대조 | 원본 사례 참조; 기존 팀원 자료 재판독, 별도 독립 실행 아님 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R04-R05-PLATFORM-REFERENCE-20261211.json) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md) / [3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/artifacts/research/R03-R05-PLATFORM-CROSSCHECK-20261211.json) |
| R04_직접재판독 | 기존 공개된 조사 화면의 스크린샷 직접 재판독; 실행·원시 통신 재검증과 다름; 원본 접근·재판독 범위 확인 | [1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphople-mvp-20261210/08_delete_confirm.png) / [2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/hiphople-mvp-20261210/01_write_empty.png) |

## 미확인 및 검증 범위

- 기존 글 수정 및 재조회
- 자동 저장 복원/취소 결과와 저장 HTTP
- 전체 분류별 가격 표시 조건 및 첨부·서버 제약
- 쓰기 요청 원문, 삭제 확인 URL
- 전체 화면/업무별 직접 원본 대조와 공동 판정 필요; 근거 파일 위치 확인은 내용 검증과 구분.

경로·입력·근거 완전성 확정 전. 제출된 R03 문서와 기존 구조화 자료의 대조/정의이며 원본 영상 전수 재생·HTML/DOM/HAR·서버 집행·실제 외부 실행 및 독립 검증은 수행하지 않았다.
