# 크몽 — 팀원 관측 자료 기반 URL별 CRUD

등록 대상: 서비스 1건(`gigId`). 기준 도메인: `https://kmong.com`. **12/09~12/11 R03·R04·R05 기존 관측 자료만 사용.** 12/14 R01 브라우저 확인 및 예시의 추정 전이는 제외. 보컬/랩, 신규/기존, 실제 화면/서버 메타/실행 결과를 구분한다. [JSON 원본](kmong.json) · [이전 형식 예시](https://github.com/ik-e/chaja-you/blob/b45379d374a876911d26592072103351b05b13d3/docs/artifacts/research/platform-reference-20261212/page-crud/kmong.md).

## 1. 도식

```mermaid
flowchart TD
    H["홈 /"]
    A["전문가 인증<br/>URL 미확인"]
    Q["프로필 관리<br/>URL 미확인"]
    M["내 서비스 /my-gigs"]
    N["신규 제목·카테고리<br/>URL 미확인"]
    F["레슨 입력 폼<br/>URL·신규 연결 미확인"]
    E["서비스 편집 /my-gigs/edit/ID"]
    S["제출 확인창<br/>편집 URL"]
    W["제출 응답 WAITING<br/>직후 화면 URL 미확인"]
    D["D 삭제: 실행 전이 미관측"]
    P["공개 상세 URL·진입 미확인"]

    H -->|"공통 · 대상 무관<br/>계정 아이콘에 마우스 올리기"| H
    M -.->|"C · 신규<br/>서비스 등록하기"| N
    N -.->|"C · 신규<br/>제목 입력·분류 선택 (연속성 미확인)"| F
    M -->|"R · 전체/특정 상태<br/>목록 행·상태별 개수 확인"| M
    M -->|"R/U · TEMP<br/>최근 임시저장 내역 또는 편집하기"| E
    E -->|"U · TEMP<br/>제목 변경·필드 입력·임시 저장하기 (URL 유지)"| E
    E -->|"R · TEMP<br/>별도로 내 서비스 목록 이동"| M
    E -.->|"C · 기존 TEMP<br/>제출하기"| S
    S -.->|"C · 기존 TEMP<br/>확인란 2개 선택 → 제출하기"| W
    W -.->|"R · WAITING<br/>이후 내 서비스 상태 확인"| M
    M -.->|"U · WAITING<br/>제출 취소 → 제출 취소하기 (TEMP 복귀)"| M
```

연결선: 목적 · 대상(등록물 상태) / 사용자 행동. 실선: 스크린샷과 관측 기록으로 연결된 전이. 점선: 관측 보고·부분/연속성 미확인. 분리된 노드는 실제 연결을 확인하지 못한 화면/업무다. 홈에서 내 서비스까지 진입 전이, 신규 최초 저장·공개, 판매중 편집·삭제는 연결하지 않는다.

## 2. URL별 전이 규칙과 입력 폼

### `/` — 홈페이지 (KMONG-P01)

**상태 조건:** R04 로그인 전문가 계정에서 관측. 주문 관리·마이크몽·프로필 관리·전문가센터·로그아웃 표시. 해당 사례 전문가 인증/프로필 등록 완료 표시(보편적 필수 전제 아님). [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [H1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png)

| 목적 | 대상 상태 | 추가 조건 | 사용자 행동 | 도착·결과 | 근거 |
| --- | --- | --- | --- | --- | --- |
| 공통 | 무관 | 로그인 유지 | 계정 아이콘에 마우스를 올림 | `/` · 동일 URL 계정 메뉴 표시; 내 서비스까지 연속 전이 미관측 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [H1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) |


입력 폼 없음(레슨 CRUD 관련).


### URL 미확인 — 전문가 인증 (KMONG-P04)

**상태 조건:** R05 로그인 전문가, 인증 진입/안내 영상 1-1·1-2 기록. 등록에 필요한 조건·접근 URL 미확인. [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139)

실행 전이 추가 확인 필요. 관측되지 않은 행동·URL을 임의로 연결하지 않음.


입력 규격 미확인.
미확인: 정확 URL·폼·완료 후 경로

### URL 미확인 — 프로필 관리 (KMONG-P05)

**상태 조건:** R05 로그인 전문가, 1-3-1~1-3-3 기록. 주소·작성 완료 필수 조건 미확인. [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) · [H1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png)

실행 전이 추가 확인 필요. 관측되지 않은 행동·URL을 임의로 연결하지 않음.


**프로필 항목(파일명 기반, 상세 미기록)**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 활동 지역 | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 총 경력 | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 학력 | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 소개 | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 상세 경력 | 미확인 | 미확인 | 영상 파일명에 항목 존재, 세부 형식·필수·허용값 미기록 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |



### `/my-gigs` — 내 서비스 (KMONG-P06)

**상태 조건:** 로그인 전문가 모드. R04 화면의 프로필·인증 완료는 해당 사례만. R05 별도 보컬 TEMP 3건. 탭 전체/승인 전/판매중/비승인/판매 중지. [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [N1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) · [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343)

| 목적 | 대상 상태 | 추가 조건 | 사용자 행동 | 도착·결과 | 근거 |
| --- | --- | --- | --- | --- | --- |
| C | 신규(등록물 없음) | 로그인 전문가; 화면에서 등록 한도 확인 | 서비스 등록하기 | `URL 미확인` · 신규 등록 폼 진입(영상 기록); 실제 주소 미확인 (보고) | [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| R | 전체/기존 등록 대상 | 로그인 전문가 | 내 서비스 목록 열어 대상 행/최근 임시저장·상태별 개수 확인 | `/my-gigs` · 상태·ID 표시·제목·분류·가격·등록/수정일·최근 저장 시각 조회. 필터별 실제 쿼리/클릭 결과 미확인 (관측) | [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [N1](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) |
| R | TEMP | 본인 기존 대상 | 최근 임시저장 내역 또는 편집 링크 선택 | `/my-gigs/edit/{gigId}` · 기존 입력값 표시; GET draft/status, TEMP 확인. 수정 작업의 재조회와 구별 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| U | TEMP | 본인 기존 대상 | 최근 임시저장 내역 또는 편집 링크 선택 | `/my-gigs/edit/{gigId}` · 기존 대상 편집 진입 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| U | WAITING | 12/09 기존 랩 초안 제출 사례 | 제출 취소 → 확인창 → 제출 취소하기 | `/my-gigs` · 동일 ID TEMP 복귀·보유수 4→3, 당일 제출수 1 유지. 확인창 원본 미보존 (보고) | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |
| U | SELLING | 판매중 행 | 편집하기 버튼 표시(클릭 미관측) | 미확인 · 도착·수정·재심사 결과 미확인 (부분) | [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) |
| D | SELLING | 판매중 행 | 더보기 (…) 버튼 표시(클릭 미관측) | 미확인 · 삭제 메뉴·확인창·삭제 전이/결과 미관측. 정적 DELETE 보고와 구별 (부분) | [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [J](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L245-L249) · [D0](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) |

- 한도: 보유 100, 하루 신규 제출 5(N1 200, L1 화면). TEMP 및 WAITING 집계 차이 주의.
- 실제 상태값 관측 기록: TEMP/WAITING/SELLING/SELLING_HIDDEN/REJECTED/SUSPEND. 승인 전 탭 이름만으로 심사 접수 판단 금지.
조회 항목: 서비스 ID(gigId) · 제목 · 카테고리 · 가격 · 상태 · 등록일 · 수정일 · 최근 임시저장 시각 · 상태별 건수
입력 폼 없음(레슨 CRUD 관련).


### URL 미확인 — 신규 제목·카테고리 화면 (KMONG-P07)

**상태 조건:** R05 로그인 전문가·신규 보컬 레슨 작성. 영상 2-1-2/2-2 기록. 정확 URL은 팀원 기록에 없음. [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) · [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png)

| 목적 | 대상 상태 | 추가 조건 | 사용자 행동 | 도착·결과 | 근거 |
| --- | --- | --- | --- | --- | --- |
| C | 신규 | 제목과 단계별 분류 선택 | 제목 입력 및 1~3차 카테고리 선택 | `URL 미확인` · 보컬 레슨 입력 폼 관측 기록; 클릭 버튼명·정확 URL·ID 생성 시점 및 두 영상의 연속성 미확인 (부분) | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |


**신규 등록**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 제목 | 한 줄 문자열 | 필수 표시 | 최소 10자 안내, 30자 카운터, 특수문자 제한 안내(신규 영상 기록에는 허용문자 목록 미기록) | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 1차 카테고리 | 단계별 단일 선택 | 필수 표시 | 취미 레슨 선택 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 2차 카테고리 | 단계별 단일 선택 | 필수 표시 | 1차에 종속; 보컬·랩 레슨 선택 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 3차 카테고리 | 단계별 단일 선택 | 보컬 분류 필수 표시 | 2차에 종속; 보컬 레슨 선택; 다른 분류의 하위 단계 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |



### URL 미확인 — 레슨 입력 폼(신규 경로 연결 미확인) (KMONG-P07-FORM)

**상태 조건:** R05 영상 3-1 화면 기록. 앞 신규 세션과 같은 ID인지 미확인. 3-2는 R03 대조에서 기존 편집 URL 확인, 신규 분기 증거로 쓰지 않음. [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) · [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37)

실행 전이 추가 확인 필요. 관측되지 않은 행동·URL을 임의로 연결하지 않음.


**R05 화면 기록에서 확인 가능한 규격만**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 모집 형태 | 선택 | 필수 표시 | 개인레슨 관측; 전체 선택·복수 여부 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 서비스 설명 | 서식 편집기 | 필수 표시 | 최소 100자, 20,000자 카운터 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 메인 이미지 | 복수 파일 입력 | 필수 표시 | 1~4장 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 상세 이미지 | 복수 파일 입력 | 선택 표시 | 최대 9장 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 서비스 제공 절차 | 서식 편집기 | 필수 표시 | 최소 50자, 20,000자 카운터 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 의뢰인 준비사항 | 서식 편집기 | 필수 표시 | 최소 50자, 20,000자 카운터 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 진행 방식·지역 | 선택 및 텍스트 | 지역 필수 표시 | 오프라인 지역/상세 지역/상세 주소 표시; 온라인 미팅 장소 필수 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 기본 가격 및 추가 가격 | 텍스트/숫자/드롭다운·옵션 | 기본 가격 필수 표시 | 공통 입력 구역 확인, 신규 조건의 정확한 범위 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 검색 키워드·FAQ·작업 전 요청사항 | 목록/추가 항목 | 기본 선택 | 요청 질문·답변유형·답변 필수 설정 표시; 하위 규격 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 추가 정보 | 접힌 영역 | 미확인 | 실제 하위 필드·규격 신규 조건에서 미확인 | [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |

미확인: 신규 입력 폼 정확 URL·기존 편집 폼과 동일성 · 하단 임시 저장하기/제출하기 버튼 표시 보고, 신규 저장·최초 접수 실제 클릭/결과 미관측

### `/my-gigs/edit/{gigId}` — 서비스 편집 (KMONG-P08)

**상태 조건:** 로그인 전문가, 본인 기존 TEMP. 랩 15/1507/150702: R04 12/10~11, 보컬 15/1507/150701: R05 12/11 및 R03 3-2 재판독. WAITING/SELLING 편집 가능 여부는 실제 전이 미검증. [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) · [E6](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/06b_tempsaved_toast_videoframe.png) · [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343)

전체 URL: `/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId}`

| 목적 | 대상 상태 | 추가 조건 | 사용자 행동 | 도착·결과 | 근거 |
| --- | --- | --- | --- | --- | --- |
| R | TEMP | 편집 화면 진입 | 기존 제목·상세·가격·핵심·추가 정보 확인 | `/my-gigs/edit/{gigId}` · 기존 값 조회(GET draft/status 200). 저장 후 재진입에서도 값 일치 보고 (관측) | [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) · [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) |
| U | TEMP | 기존 편집 화면 | 제목 편집 → 입력 → 변경하기 | `/my-gigs/edit/{gigId}` · 제목 팝업 닫힘·변경 안내·즉시 PUT 200 보고; 전체 20모듈 전송 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [E5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/02_basic_title_changed.png) |
| U | TEMP | 상세 정보 | 서비스 설명·모집 형태·절차·준비사항 입력/선택 | `/my-gigs/edit/{gigId}` · 같은 URL 폼 값 변경. 전체 저장 후 대조 (관측) | [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| U | TEMP | 이미지 규격에 맞는 기존 파일 | 메인 이미지 삭제 → 추가·파일 선택 | `/my-gigs/edit/{gigId}` · 메인 이미지 POST 200 보고·업로드, 폼 값 변경 (관측) | [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [E2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) |
| U | TEMP | 진행 방식 오프라인/온라인 | 온라인 선택 또는 지역/상세 지역 선택 | `/my-gigs/edit/{gigId}` · 온라인 미팅 장소 또는 오프라인 지역·상세주소 폼 표시; 협의 분기 전체 미검증 (관측) | [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) · [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| U | TEMP | 패키지 켜짐 | 패키지로 설정 스위치 끄기 | `/my-gigs/edit/{gigId}` · STANDARD 활성·DELUXE/PREMIUM 비활성 표시, 이전 값 저장 여부 미확인 (보고) | [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| U | TEMP | 활성 등급 | 가격·작업 기간·수정 횟수·레슨 시간·레슨 횟수 입력/선택 | `/my-gigs/edit/{gigId}` · 화면 값 변경; 금액 입력만으로는 저장되지 않았음(12/10 리허설) (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| U | TEMP | 판매 핵심/추가 정보 | 키워드 입력·FAQ/요청사항/요약/커리큘럼/가능일 추가 및 값 입력 | `/my-gigs/edit/{gigId}` · 행 추가·입력 표시; 8개 모듈 저장 후 반영 기록 (관측) | [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [E7](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) · [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [E9](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) · [E10](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) · [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) |
| U | TEMP | 기존 초안 값 입력 후 | 임시 저장하기 | `/my-gigs/edit/{gigId}` · 같은 편집 URL 유지·저장 안내, PUT 200 및 TEMP 유지 기록 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [E6](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/06b_tempsaved_toast_videoframe.png) |
| R | TEMP | 저장 안내 이후 | 별도로 내 서비스 목록 이동(정확 버튼/경로 미기록) | `/my-gigs` · 최근 임시저장 시각 갱신; 같은 대상 재열기와 값 비교 (관측) | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) |
| C | 기존 TEMP(첫 생성 아님) | 12/09 기존 초안 제출 | 제출하기 → 확인창 표시 | `/my-gigs/edit/{gigId}` · 확인란 2개·심사 중 편집 불가 안내 보고. 팝업 원본 미보존 (보고) | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |
| C | 기존 TEMP(첫 생성 아님) | 확인창 2개 확인 후 | 제출하기 | 미확인 · POST 200→WAITING, 보유 3→4, 당일 0→1. 후속 자동 호출 차단·오류창; 직후 URL 미확인. 이후 목록에서 상태 확인 (보고) | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |

- 20모듈 일괄 PUT 보고; TITLE 변경하기도 즉시 전체 스냅샷 저장. 가격 입력만은 저장 아님.
- 제출 확인란 두 개를 체크하지 않은 실행, 판매중 수정, 신규 등록 폼과의 동일성, 실제 서버 거부/최신 전체 선택지 미확인.
**제목·카테고리**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 제목 | 문자열 | 필수 | 10~30자; 특수문자 : + - # / . ( ) 허용; 제목 금지어 별도 응답 | [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E5](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/02_basic_title_changed.png) |
| 카테고리 | 코드 3단 | 메타 필수 | 기존 랩 15/1507/150702, 보컬 15/1507/150701; 변경하기 버튼은 표시됨; isOverwritable:false 기록, 실제 카테고리 변경 클릭/허용 여부 미확인 | [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) |

**상세 정보**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 서비스 설명 | HTML 문자열/서식 편집기 | 필수 | 100~20,000자(태그 제외 표시); 화면 안내 꺾쇠(&lt;)·백틱 금지; 금지어 응답 별도 | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) |
| 모집 형태 | 선택 그룹 | 필수 | 개인레슨·그룹교육·기업강의. 화면 개인레슨/단일 선택 기록, 응답 최대 선택 제한 없음 기록: 실제 복수 선택 가능 여부 미확인 | [D0](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) · [Q2](https://github.com/ik-e/chaja-you/blob/a6109d0eba46df212da49f6fcce46441233301ca/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md#L73-L91) |
| 메인 이미지 | 파일 배열 | 필수 | 1~4장; 652×488px PNG/JPG 안내, 추가·삭제·순서 변경 안내. 실제 거부 경계 미검증 | [E2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| 상세 이미지 | 파일 배열 | 선택 | 0~9장; 가로 652~2000px, 세로 3000px 이하, PNG/JPG/GIF | [E2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 동영상 | 파일 배열 | 선택 | 0~6개; 합계 500MB 이하, MP4 | [E2](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 서비스 제공 절차 | HTML 문자열 | 필수 | 50~20,000자 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 의뢰인 준비사항 | HTML 문자열 | 필수 | 50~20,000자 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [V](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) |
| 진행 방식 | 온라인/오프라인 선택 | 지역 모듈 필수 | 장소 최대 5곳; 선택에 따라 하위 폼 전환 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) |
| 지역 | 드롭다운 | 오프라인 필수 표시 | 상위 지역 코드, 관측 예 강남/서초; 전체 선택지 미기록 | [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) · [Q2](https://github.com/ik-e/chaja-you/blob/a6109d0eba46df212da49f6fcce46441233301ca/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md#L73-L91) |
| 상세 지역 | 드롭다운 | 오프라인 필수 표시 | 지역 종속; 관측 예 신사. R03 지역 선택 후 상세 지역 필수 표시 | [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [Q2](https://github.com/ik-e/chaja-you/blob/a6109d0eba46df212da49f6fcce46441233301ca/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md#L73-L91) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| 상세 주소 | 문자열 | 오프라인·협의 불가에서 필수 표시 | 공란 시 입력 경고 직접 확인; 협의 가능일 때의 완화는 정적 JS 기록(D0), 실행 미검증 | [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [D0](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) |
| 상호 협의 가능 | 스위치 | 미확인 | OFF 화면 확인; 상세 주소 조건은 정적 기록만 | [E3](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) · [D0](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) |
| 온라인 미팅 장소 | 문자열 | 미확인 | 온라인 선택 시 표시(R03 재판독). R04 12/09 공란 저장·제출 성공 기록 1사례, 일반화 금지 | [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) · [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |

**가격 정보**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 패키지로 설정 | 체크박스 기반 스위치 | 선택 | ON STANDARD/DELUXE/PREMIUM, OFF STANDARD만 활성. 나머지 표시값 회색 유지, 실제 저장·복원 미확인 | [Q](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 패키지 제목 | 문자열 | 활성 등급별 필수 | 1~20자 | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 패키지 설명 | 문자열 | 활성 등급별 필수 | 1~60자 | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 금액(VAT 포함) | 숫자 | 활성 등급별 필수 | 5,000~99,900,000원, 1,000원 단위(서버 메타); 천 단위 쉼표 표시 | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [A](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) |
| 작업 기간 | 드롭다운 | 활성 등급별 필수 | 1~90일(메타) | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 수정 횟수 | 드롭다운 | 활성 등급별 필수 | 0~15회(메타) | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 1회당 레슨시간 | 드롭다운 | 활성 등급별 필수 | 30~540분, 15분 단위(메타) | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 레슨 횟수 | 드롭다운 | 활성 등급별 필수 | 1~50회(메타) | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 준비물 제공 포함 | 체크/수량 | 선택 | 1~30세트(메타), 수량 활성화 후 UI/전송 미관측 | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 강의실 제공 포함 | 체크/수량 | 선택 | 1~30시간(메타), 수량 활성화 후 UI/전송 미관측 | [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) |
| 빠른 작업 | 추가 가격 옵션 | 선택 | 1~90일(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 추가 수정 | 추가 가격 옵션 | 선택 | 0~15회(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 레슨 시간 추가 | 추가 가격 옵션 | 선택 | 30~540분, 15분 단위(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 레슨 횟수 추가 | 추가 가격 옵션 | 선택 | 1~50회(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 준비물 제공 비용 추가 | 추가 가격 옵션 | 선택 | 1~30세트(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 강의실 제공 추가 | 추가 가격 옵션 | 선택 | 1~30시간(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 맞춤 옵션 | 추가 가격 옵션 | 선택 | 메타 범위 없음(R05 메타 기록); 활성화 후 하위 입력·가격·저장 조건 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [E4](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) |
| 수정 및 재진행 안내 | 문자열 | 메타 필수 | 20~20,000자. 수정 횟수 1회 이상인 사례에서 입력·저장. 전부 0회일 때 숨김/null은 JS 기록, 실제 수락 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [D0](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) |

**판매 핵심 정보**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 검색 키워드 | 문자열 배열 | 선택 | 0~5개, 각 20자; 꺾쇠(&lt;)·백틱 금지 안내; 금지어 응답 | [E7](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [V2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) · [N2](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) |
| FAQ 질문 | 반복 문자열 | 행 추가 시 필수 표시 | 최대 50건, 질문 각 255자 | [E7](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| FAQ 답변 | 반복 문자열 | 행 추가 시 필수 표시 | 최대 50건, 답변 각 255자 | [E7](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 요청할 질문 | 반복 문자열 | 행 추가 시 필수 표시 | 255자 | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 답변 유형 | 선택 | 행 추가 시 필수 표시 | 서술형 관측; 전체 옵션 미확인 | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 필수로 요청할게요 | 스위치 | 선택 | 의뢰인의 답변 필수 여부. 판매자 필드 필수와 구분 | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 답변 선택지 | 배열(서버 구조) | 미확인 | selections 키 확인; 선택형 분기의 화면·필수·범위 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |

**추가 정보**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 대상자 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [E9](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| 서비스 내용 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [E9](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| 준비물 | 문자열 목록 | 선택 | 각 0~4개(빈 모듈 화면 관측); 항목을 입력하면 1~50자(서버 메타) | [E8](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) · [E9](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| 커리큘럼 설명 | 회차별 문자열 | 선택 모듈 | 최대 20회차, 각 20~500자, 꺾쇠(&lt;)·백틱 금지 안내 | [E10](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) |
| 커리큘럼 이미지 | 이미지 추가 버튼 | 선택/필수 미확인 | 회차마다 이미지 추가 표시. 파일 규격·개수·업로드·서버 url 필드와의 매핑 미확인 | [E10](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) · [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 커리큘럼 URL | 서버 구조 키 | 미확인 | curriculums[].url 존재 보고; 직접 URL 입력 칸인지 이미지 참조인지 미확인 | [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) · [E10](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) |
| 가능 요일 | 드롭다운 | 선택 모듈 | 행 단위 반복; 화·목·토 3행 입력 후 재조회 확인; 전체 옵션/최대 행 미확인 | [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) · [B](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 가능 시작 시간 | 드롭다운(시각) | 선택 모듈 | 요일별 시작 시간; 시간 범위·간격 미확인(validation null) | [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |
| 가능 종료 시간 | 드롭다운(시각) | 선택 모듈 | 요일별 종료 시간; 시작/종료 조합 제약 미확인 | [E11](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) · [M](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) |

**제출 확인 팝업(12/09 보고; 원본 미보존)**

| 입력 | 형식 | 필수·조건 | 제약 | 근거 |
| --- | --- | --- | --- | --- |
| 자격 증빙 안내 확인 | 체크박스 | 미확인 | 선택하고 제출한 사례만 | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |
| 금지 표현 삭제 확인 | 체크박스 | 미확인 | 선택하고 제출한 사례만 | [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) |



### URL 미확인 — 공개 서비스(후보) (KMONG-P09)

**상태 조건:** 팀원 자료에 판매중 상태·행 표시는 있으나 공개 상세 실제 URL 및 클릭 진입 기록 미확인. [L1](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) · [S](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343)

실행 전이 추가 확인 필요. 관측되지 않은 행동·URL을 임의로 연결하지 않음.


입력 규격 미확인.
미확인: 공개 상세 URL/내용, 심사 승인→공개, 동일 gigId의 공개값 일치

## 3. 기존 관측 자료로 채울 수 없는 항목

- 홈→내 서비스 연속 진입 행동/URL, 비로그인·세션 만료, 전문가 인증·프로필의 필수 전제 및 URL.
- 신규 등록 첫 URL, 다음 버튼 정확 라벨과 이후 URL, 신규 gigId 생성·최초 저장/심사 접수/심사 승인·공개. 기존 TEMP 결과로 대체 금지.
- 상태 탭별 실제 URL/요청, 공개 서비스 URL/조회, SELLING 편집 및 재심사·WAITING 편집 차단 실제 동작.
- 서비스 삭제: 판매중 더보기 버튼 표시 외 메뉴·확인창·삭제 가능 상태·실제 DELETE/결과 미관측. 정적 분석 경로 공개본 가림.
- 입력: 신규·기존 규격 동일성, 타 카테고리, 모집 형태 복수 여부, 카테고리 변경하기 동작, 추가 가격의 활성화 후 하위 필드·가격, 커리큘럼 이미지/URL 연결, 시간 조합·전체 선택지, 실제 서버 거부.
- 원시 HTML/DOM/JS/HAR 및 12/09 확인창은 미보존/접근 제한. R05 영상 직접 재생 미수행(저장소 원본 접근 시도 실패). 기록과 13장 화면 직접 대조 범위로 한정.

<details>
<summary>관측 근거 색인 및 이번 확인 범위</summary>

| ID | 출처 | 관측 조건/범위 | 한계·확인 사항 |
| --- | --- | --- | --- |
| A | [R04 12/10 실제 편집·저장 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md#L73-L85) | 로그인 전문가·기존 랩 TEMP, 제출 없음. 00:00~01:41  | 보고서의 영상 구간과 실행 기록. 이번 MP4 직접 재생 아님. |
| B | [R04 12/11 전 구역 재입력 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L44-L87) | 로그인 판매자·기존 랩 TEMP(15/1507/150702). 00:00~03:18, 쓰기 3건 200  | 보고서 및 연결 캡처. 원시 요청/응답 직접 미열람. |
| M | [R04 12/11 GET draft 서버 메타](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_크몽_임시저장본_재입력_화면녹화_상세보고서_v0.1.md#L92-L127) | 동일 랩 TEMP; 서버 제공 validation·extraData와 모듈 구조  | 메타 수치 보고; 경계값 실제 서버 거부 미시험. |
| S | [R04 12/09 제출·취소 실호출 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L321-L343) | 기존 랩 TEMP의 제출 200→WAITING, 후속 요청 시험 차단·오류창, 취소 200→TEMP  | 원문·팝업 캡처 미보존/접근 제한. 신규 생성·심사 승인 아님. |
| J | [R04 JS 정적 분석 기록](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-09_R04_7개플랫폼_연계_API_DB_역분석_보고서_공개본_v0.6.md#L245-L249) | 12/09 내려받은 JS 정적 분석  | 삭제 후보 경로 발견 보고. 실제 클릭/DELETE/응답 아님; 정확 URL 가림, JS 원본 미열람. |
| V | [R05 영상·화면 관측 기록](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L57-L139) | 12/10 영상 1-1~3-2, 보컬 레슨. 신규 진입 및 기존 편집 관측 구분.  | 기존 영상 구간 보고·색인; 이번 MP4 재생 불가. 신규 URL과 2-2→3-1 연속성/ID 생성 미확인. |
| N1 | [R05 NW-KM-01 목록 네트워크](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) | 12/11 로그인 전문가·기존 TEMP 3건; GET 6건 200 관측 자료/NW-KM-01 | 한도·상태 개수, 목록 항목 API 및 상태별 쿼리는 미관측. |
| N2 | [R05 NW-KM-02 편집 네트워크](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-NETWORK-API-OBSERVATION-20261211.json) | 12/11 기존 보컬 TEMP(15/1507/150701); GET 6건 200 관측 자료/NW-KM-02 | draft/status/authentication/categories/forbidden-keywords/places. 가림 구조 기록, 원문 미보존. |
| V2 | [R05 서버 폼 정의·조건 분기](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.md#L141-L190) | 기존 보컬 TEMP의 validation 및 영상·DOM 기록  | 신규 규격에 전부 일반화하지 않음; 서버 거부 미관측. |
| Q | [R03 R05 영상 교차검토](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R03/workspace/platform-observation/09_R05_교차검토.md#L9-L37) | 3-2 00:00.5 기존 보컬 편집 URL·온라인 전환·패키지 OFF 확인  | R03의 기존 원본 재판독 기록. 별도 플랫폼 실행 아님. |
| Q2 | [R03 기존 랩 편집 실험](https://github.com/ik-e/chaja-you/blob/a6109d0eba46df212da49f6fcce46441233301ca/docs/members/R03/workspace/test/LIVE-KMONG-EXPERIMENT.md#L73-L91) | 12/09 Playwright 기존 초안 입력, 저장·심사 차단  | 관측된 화면 입력에 한정, 도구 검증값/계획은 근거 제외. |
| D0 | [R04 자체검증의 삭제·준비·입력 조건](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-11_R04_7개플랫폼_조사자료_자체검증_보고서_v0.2.md#L167-L222) | 기존 조사 자료 자체 대조  | 삭제 미관측. JS 정적 조건은 실제 동작과 구분. |
| H1 | [R04 kmong-mvp-20261210/04_login_account_menu.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/04_login_account_menu.png) | 12/10 로그인 전문가, 기존 랩 TEMP 사례  | 로그인 메뉴, 프로필·인증 완료 표시, 첫 판매 준비 80% |
| L1 | [R04 kmong-mvp-20261210/07_result_mygigs_tempsaved.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/07_result_mygigs_tempsaved.png) | 12/10 로그인 전문가, 기존 랩 TEMP 사례  | 내 서비스·전문가 모드·등록 한도·최근 임시저장·상태 탭 및 판매중 행 버튼 |
| E1 | [R04 kmong-reentry-20261211/01_editor_start.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/01_editor_start.png) | 12/11 기존 랩 TEMP 사례  | 카테고리 변경하기 버튼 표시, 4구역, 설명 필수·최소100·20000 카운터·특수문자 제한 |
| E2 | [R04 kmong-reentry-20261211/03_detail_desc_meta_image.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/03_detail_desc_meta_image.png) | 12/11 기존 랩 TEMP 사례  | 메인/상세 이미지 및 동영상 개수·크기·형식·추가·삭제 |
| E3 | [R04 kmong-reentry-20261211/04_detail_place.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/04_detail_place.png) | 12/11 기존 랩 TEMP 사례  | 오프라인 지역/상세지역/상세주소 필수 표시 및 협의 토글, 주소 공란 경고 |
| E4 | [R04 kmong-reentry-20261211/06_price_selects.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/06_price_selects.png) | 12/11 기존 랩 TEMP 사례  | 패키지 3등급·필수 행·선택 체크·추가 가격 버튼 |
| E5 | [R04 kmong-mvp-20261210/02_basic_title_changed.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/02_basic_title_changed.png) | 12/10 로그인 전문가, 기존 랩 TEMP 사례  | 제목이 변경되었다는 안내 |
| E6 | [R04 kmong-mvp-20261210/06b_tempsaved_toast_videoframe.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-mvp-20261210/06b_tempsaved_toast_videoframe.png) | 12/10 로그인 전문가, 기존 랩 TEMP 사례  | 저장 완료 안내, 주소창에 기존 랩 편집 URL 유지 |
| E7 | [R04 kmong-reentry-20261211/07_core_keyword_faq.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/07_core_keyword_faq.png) | 12/11 기존 랩 TEMP 사례  | 키워드 5/5·20자, FAQ 행의 질문·답변 필수 표시·255자, 추가/삭제 |
| E8 | [R04 kmong-reentry-20261211/08_core_instruction.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/08_core_instruction.png) | 12/11 기존 랩 TEMP 사례  | 작업 전 요청사항·서술형·필수로 요청 스위치; 요약 3종 0/4 |
| E9 | [R04 kmong-reentry-20261211/09_additional_summary.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/09_additional_summary.png) | 12/11 기존 랩 TEMP 사례  | 대상자·서비스 내용 각 3/4, 50자 카운터, 추가/삭제 |
| E10 | [R04 kmong-reentry-20261211/10_additional_curriculum.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/10_additional_curriculum.png) | 12/11 기존 랩 TEMP 사례  | 회차 설명 20~500자·이미지 추가 버튼·특수문자 안내 |
| E11 | [R04 kmong-reentry-20261211/14_reopened_timetable.png](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/screenshots/kmong-reentry-20261211/14_reopened_timetable.png) | 12/11 기존 랩 TEMP 사례  | 재진입 뒤 4회차·가능일 3행과 요일별 시작/종료 드롭다운 |

직접 열람: R04 기존 스크린샷 13장. R03/R04/R05의 보고와 네트워크 구조 기록 대조. MP4·원시 HTML/DOM/JS/HAR 전체 재판독 및 독립 실행 검증은 하지 않았다. 팀원 자료에서 확인되지 않은 사항은 미확인으로 유지. 본문은 작성·자체 검토본으로, 플랫폼 지원·실행 승인·DB 채택 판정이 아니다.

</details>
